"""Dual-NNUE Scout-384 Small Net distiller & MCHSMAL5 quantizer for Machete Titan.

Trains a compact L3-resident small network (16 king buckets x 768 -> 384 SCReLU, ~9.4 MiB,
42.8x smaller than Titan-36's 402.7 MiB) distilled from Titan-36 (Track A, Stockfish-free)
or a Titan-36 + Searchless-270M blend (Track B).

At runtime in Machete:
  - Maintain lazy dual accumulators; evaluate Scout-384 first (~4-6x faster carry + SCReLU).
  - If |eval_small| > T (e.g. 240-320 cp) or eval_small is safely outside [alpha, beta],
    return eval_small immediately without touching Titan-36's 402 MiB feature table.
  - On all close/critical positions, run full Titan-36 Big (with exact eval cache + fused AVX2).

Binary format MCHSMAL5 (matches MCHPHSE5 quantization QA=255, QB=64, QO=256, SCALE=150):
  Header (32 bytes): <8s6I = b"MCHSMAL5", 16*768, width (384), 255, 64, 150, 8
  Payload:
    feature_weights: [16, 768, width] int16   (9,437,184 B for width=384)
    feature_bias:    [width]          int16   (768 B)
    output_weights:  [8, 2, width]    int16   (12,288 B)
    output_bias:     [8]              int32   (32 B)
  Total file size (width=384): 9,450,304 bytes (~9.01 MiB).
"""

from __future__ import annotations

import argparse
import hashlib
import os
import struct
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from searchless_losses import HLGaussLoss, TitanSearchlessHead

SCOUT_BANKS = 16
SCOUT_INPUTS = 768
SCOUT_BUCKETS = 8
QA = 255
QB = 64
QO = 256
SCALE = 150


def scout_header(width: int = 384) -> bytes:
    return struct.pack("<8s6I", b"MCHSMAL5", SCOUT_BANKS * SCOUT_INPUTS, width, QA, QB, SCALE, SCOUT_BUCKETS)


def route_scout(rows: torch.Tensor):
    """Extract (features [2B, 32], king_zone_0_15 [2B], output_bucket [B]) from Titan 68-int16 rows."""
    n = rows[:, 66].int() & 63
    x = rows[:, :64].reshape(-1, 32)
    sq = torch.where((x >= 320) & (x < 384), x - 320, 0).sum(1, dtype=torch.int32)
    zone = (sq & 7) + 4 * ((sq >= 8).int() + (sq >= 16).int() + (sq >= 32).int())
    bucket = ((n - 2) // 4).clamp(0, SCOUT_BUCKETS - 1).long()
    return x, zone.long(), bucket


class ScoutNet(nn.Module):
    """16-king-bucket x 768 -> width (384 or 256) SCReLU small network."""

    def __init__(self, width: int = 384, seed: int = 20261224):
        super().__init__()
        self.width = width
        gen = torch.Generator(device="cpu").manual_seed(seed)
        # Shared base + 16 king-zone residuals (folded into [16, 768, width] on export)
        self.shared = nn.Parameter(torch.empty(SCOUT_INPUTS, width).uniform_(-0.02, 0.02, generator=gen))
        self.regional = nn.Parameter(torch.zeros(SCOUT_BANKS, SCOUT_INPUTS, width))
        self.fb = nn.Parameter(torch.full((width,), 0.05))
        self.ow = nn.Parameter(torch.empty(SCOUT_BUCKETS, 2, width).uniform_(-0.02, 0.02, generator=gen))
        self.ob = nn.Parameter(torch.zeros(SCOUT_BUCKETS))
        self.aux_head = TitanSearchlessHead(width=width, buckets=SCOUT_BUCKETS, num_bins=128)

    def folded(self) -> torch.Tensor:
        return (self.shared.unsqueeze(0) + self.regional).clamp(-1.98, 1.98)

    def forward(self, rows: torch.Tensor, qt: bool = False):
        x, zone, bucket = route_scout(rows)
        w = self.folded()

        def quant(v: torch.Tensor, s: float) -> torch.Tensor:
            return v + (torch.round(v * s) / s - v).detach() if qt else v

        w_q = quant(w, QA).reshape(SCOUT_BANKS * SCOUT_INPUTS, self.width)
        keep = x != SCOUT_INPUTS
        idx = zone[:, None] * SCOUT_INPUTS + torch.where(keep, x, 0).long()
        # EmbeddingBag-style exact gather sum (fast on both RTX 4060 Ti and H200)
        u = (w_q[idx] * keep.unsqueeze(-1).float()).sum(dim=1)
        a = (u + quant(self.fb, QA)).clamp(0.0, 1.0)
        if qt:
            a = quant(a, QA)
            s = a.square()
            a = s + (torch.floor((a.detach() * QA).round().square() / 256.0) * (256.0 / (QA * QA)) - s.detach())
        else:
            a = a.square()
        a = a.view(len(rows), 2, self.width)
        o = quant(self.ow, QO)[bucket]
        y_stm = (a * o).sum(dim=(1, 2)) + self.ob[bucket]
        y_opp = (a.flip(1) * o).sum(dim=(1, 2)) + self.ob[bucket]
        dist_logits, vol = self.aux_head(a, bucket)
        return torch.stack([y_stm, y_opp], dim=1), dist_logits, vol

    @torch.no_grad()
    def export(self, path: Path) -> str:
        p = Path(path)
        tmp = p.with_suffix(".writing")
        fw = (self.folded() * QA).round().to(torch.int16).cpu().numpy().astype("<i2", copy=False)
        fb = (self.fb * QA).round().to(torch.int16).cpu().numpy().astype("<i2", copy=False)
        ow = (self.ow * QO).round().to(torch.int16).cpu().numpy().astype("<i2", copy=False)
        ob = (self.ob * (QA * QA * QO)).round().to(torch.int32).cpu().numpy().astype("<i4", copy=False)
        assert 32 * int(np.max(np.abs(fw))) + int(np.max(np.abs(fb))) < 32768
        assert (np.abs(ow).sum((1, 2)) * 254 + np.abs(ob.astype(np.int64)) // 256).max() < 2**31
        with tmp.open("wb") as f:
            f.write(scout_header(self.width))
            fw.tofile(f)
            fb.tofile(f)
            ow.tofile(f)
            ob.tofile(f)
            f.flush()
            os.fsync(f.fileno())
        tmp.replace(p)
        return hashlib.file_digest(p.open("rb"), "sha256").hexdigest()


def distill_loss(
    outputs: torch.Tensor,
    dist_logits: torch.Tensor,
    teacher_cp: torch.Tensor,
    hl_gauss: HLGaussLoss,
    cutoff_cp: float = 300.0,
) -> torch.Tensor:
    """Margin-aware distillation loss for Big+Small Dual-NNUE gating.

    Upweights positions near the Big/Small gating boundary (|cp| <= cutoff_cp) so Scout-384
    has sharp calibration where false cutoffs would cost Elo, while remaining accurate on
    decisive positions where it returns directly.
    """
    y_stm = outputs[:, 0]
    t_logit = teacher_cp.float() / SCALE
    t_prob = torch.sigmoid(t_logit)
    # Emphasize close & gating-boundary positions (1.0 far away -> 2.0 near |cp| <= cutoff_cp)
    boundary_w = 1.0 + torch.exp(-((teacher_cp.float().abs() / cutoff_cp) ** 2))
    loss_dist = hl_gauss(dist_logits, t_prob, weight=boundary_w)
    loss_scalar = (0.5 * (torch.sigmoid(y_stm) - t_prob).square() * boundary_w).mean()
    # Direct Huber anchor in centipawn units prevents tail saturation drift
    loss_cp = (F.smooth_l1_loss(y_stm.clamp(-6, 6), t_logit.clamp(-6, 6), beta=0.25, reduction="none") * boundary_w).mean()
    return loss_dist + 0.5 * loss_scalar + 0.15 * loss_cp


def main():
    ap = argparse.ArgumentParser(description="Distill a compact Dual-NNUE Scout-384 Small Net for Titan.")
    ap.add_argument("--data", required=True, help="Path to Titan-format .npy rows (shape [N, 68] int16)")
    ap.add_argument("--teacher-cp", required=True, help="Path to teacher centipawn labels .npy (shape [N] int16/int32)")
    ap.add_argument("--out", required=True, help="Output MCHSMAL5 .nnue path")
    ap.add_argument("--width", type=int, default=384, choices=[256, 384, 512])
    ap.add_argument("--epochs", type=int, default=4)
    ap.add_argument("--batch", type=int, default=4096)
    ap.add_argument("--lr", type=float, default=1.5e-3)
    args = ap.parse_args()

    dev = "cuda" if torch.cuda.is_available() else "cpu"
    rows = torch.from_numpy(np.load(args.data, mmap_mode="r")).to(dev)
    labels = torch.from_numpy(np.load(args.teacher_cp, mmap_mode="r")).to(dev)
    assert len(rows) == len(labels)

    model = ScoutNet(width=args.width).to(dev)
    hl = HLGaussLoss(num_bins=128).to(dev)
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-4)

    for ep in range(args.epochs):
        perm = torch.randperm(len(rows), device=dev)
        qt = ep == args.epochs - 1
        total_loss = 0.0
        steps = 0
        for ix in perm.split(args.batch):
            opt.zero_grad(set_to_none=True)
            out, dlog, _ = model(rows[ix], qt=qt)
            loss = distill_loss(out, dlog, labels[ix], hl)
            loss.backward()
            opt.step()
            with torch.no_grad():
                for z in (model.ow, model.ob, model.fb):
                    z.clamp_(-1.98, 1.98)
            total_loss += float(loss)
            steps += 1
        print(f"epoch {ep + 1}/{args.epochs} qt={qt} loss={total_loss / max(1, steps):.5f}", flush=True)

    sha = model.export(Path(args.out))
    print(f"exported {args.out} ({Path(args.out).stat().st_size:,} bytes) sha256={sha}")


if __name__ == "__main__":
    main()
