"""Searchless-inspired training objectives for Machete Titan (Track A & Track B).

Implements four orthogonal losses directly targeting the failure modes observed in
Titan 0.6.4b (REPORT.md / CLOCKS.md / investigation/insight/transitions.csv):

  1. HLGaussLoss: 128-bin categorical Histogram Loss with Gaussian label smoothing
     over win probability p in [0, 1] (Ruoss et al. Searchless Chess / Farebrother
     et al. ICML 2024). Eliminates MSE variance collapse on sharp tactical positions
     while exporting cleanly to Titan's exact scalar SCReLU output head.

  2. ActionValueListNetLoss: Dense multi-move action-value distillation over legal
     successors {T(s, a_1), ..., T(s, a_K)} using teacher Q*(s, a_i) (Searchless-270M
     in Track B, or LC0 BT4 / deep-search Q in Track A). Fixes outcome-MSE quiet-move
     score compression (55.79 -> 53.28 cp in CLOCKS.md) end-to-end across all weights.

  3. PhaseBoundaryContinuityLoss: Penalizes artificial evaluation jumps across Titan's
     8 material-phase boundaries (109-121 cp MAE in transitions.csv) on real phase-
     crossing capture/promotion edges (s -> s').

  4. VolatilityHeadLoss: Trains a single scalar volatility output sigma(s) from the
     shared SCReLU hidden layer predicting action-value spread / search-swing magnitude
     to generalize search.mach's hand-coded ZONE2 queen-near-king heuristic.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

import torch
import torch.nn as nn
import torch.nn.functional as F


class HLGaussLoss(nn.Module):
    """128-bin Histogram Loss with Gaussian smoothing on win probability p in [0, 1]."""

    def __init__(self, num_bins: int = 128, sigma_ratio: float = 0.75, scale_cp: float = 150.0):
        super().__init__()
        self.num_bins = num_bins
        self.scale_cp = scale_cp
        edges = torch.linspace(0.0, 1.0, num_bins + 1)
        centers = 0.5 * (edges[:-1] + edges[1:])
        bin_width = 1.0 / num_bins
        self.sigma = sigma_ratio * bin_width
        self.register_buffer("edges", edges)
        self.register_buffer("centers", centers)

    def target_probs(self, target_p: torch.Tensor) -> torch.Tensor:
        """Convert scalar win probabilities target_p in [0, 1] to 128-bin HL-Gauss PMFs."""
        p = target_p.clamp(1e-6, 1.0 - 1e-6).unsqueeze(-1)
        cdf = 0.5 * (1.0 + torch.erf((self.edges - p) / (self.sigma * math.sqrt(2.0))))
        probs = (cdf[..., 1:] - cdf[..., :-1]).clamp_min(0.0)
        return probs / probs.sum(dim=-1, keepdim=True).clamp_min(1e-12)

    def expected_win_prob(self, logits: torch.Tensor) -> torch.Tensor:
        return (F.softmax(logits, dim=-1) * self.centers).sum(dim=-1)

    def forward(
        self,
        logits: torch.Tensor,
        target_p: torch.Tensor,
        weight: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        tgt = self.target_probs(target_p)
        loss = -(tgt * F.log_softmax(logits, dim=-1)).sum(dim=-1)
        if weight is not None:
            loss = loss * weight
        return loss.mean()


class ActionValueListNetLoss(nn.Module):
    """ListNet KL + pairwise margin loss over K legal child states of a root position.

    Because Titan evaluates states V_theta(s'), a legal move a_i from root s leads to
    child state s_i = T(s, a_i) with opponent-to-move value V_theta(s_i), so the mover's
    action value is Q_theta(s, a_i) = -V_theta(s_i).

    Args:
        tau: Softmax temperature in win-probability units (default 0.04 ~ 25 cp near 0.5).
        margin_weight: Optional pairwise hinge weight emphasizing top-1 vs runner-up separation.
        margin_eps: Minimum teacher Q gap to apply pairwise margin.
    """

    def __init__(self, tau: float = 0.04, margin_weight: float = 0.25, margin_eps: float = 0.015):
        super().__init__()
        self.tau = tau
        self.margin_weight = margin_weight
        self.margin_eps = margin_eps

    def forward(
        self,
        student_child_logits: torch.Tensor,  # [B, K] raw Titan outputs for child states (opponent POV)
        teacher_q_prob: torch.Tensor,        # [B, K] teacher win-prob Q*(s, a_i) in [0, 1] (mover POV)
        valid_mask: torch.Tensor,            # [B, K] bool mask (True for legal moves)
        root_weight: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        # Mover's predicted win probability for each legal move a_i is sigmoid(-V_theta(s_i)).
        student_q_prob = torch.sigmoid(-student_child_logits)

        neg_inf = torch.finfo(student_q_prob.dtype).min
        t_scaled = torch.where(valid_mask, teacher_q_prob / self.tau, torch.full_like(teacher_q_prob, neg_inf))
        s_scaled = torch.where(valid_mask, student_q_prob / self.tau, torch.full_like(student_q_prob, neg_inf))

        p_teacher = F.softmax(t_scaled, dim=-1)
        log_p_student = F.log_softmax(s_scaled, dim=-1)
        kl = -(p_teacher * torch.where(valid_mask, log_p_student, torch.zeros_like(log_p_student))).sum(dim=-1)

        total = kl
        if self.margin_weight > 0.0:
            # Best teacher move vs every valid alternative that trails by >= margin_eps
            best_idx = t_scaled.argmax(dim=-1, keepdim=True)
            best_t = teacher_q_prob.gather(1, best_idx)
            best_s = student_q_prob.gather(1, best_idx)
            t_gap = (best_t - teacher_q_prob).clamp_min(0.0)
            s_gap = best_s - student_q_prob
            active = valid_mask & (t_gap >= self.margin_eps)
            hinge = F.relu(t_gap - s_gap) * active.float()
            pair_loss = hinge.sum(dim=-1) / active.float().sum(dim=-1).clamp_min(1.0)
            total = total + self.margin_weight * pair_loss

        if root_weight is not None:
            total = total * root_weight
        return total.mean()


class PhaseBoundaryContinuityLoss(nn.Module):
    """Penalizes spurious evaluation discontinuities across Titan's 8 material-phase boundaries."""

    def __init__(self, scale_cp: float = 150.0, beta: float = 0.25):
        super().__init__()
        self.scale_cp = scale_cp
        self.beta = beta

    def forward(
        self,
        parent_y: torch.Tensor,        # [B] student raw eval of parent s (mover POV, /150 units)
        child_y: torch.Tensor,         # [B] student raw eval of phase-crossing child s' (opp POV)
        teacher_parent_y: torch.Tensor,# [B] teacher eval of parent s (/150 units)
        teacher_child_y: torch.Tensor, # [B] teacher eval of child s' (/150 units)
        crossed_phase: torch.Tensor,   # [B] float mask (1.0 when phase(s) != phase(s'))
    ) -> torch.Tensor:
        # On a balanced capture/exchange crossing a phase boundary, parent_y + child_y should match
        # the teacher's exact tempo/tactical delta instead of jumping by ~110 cp due to bank mismatch.
        student_jump = (parent_y + child_y).clamp(-4.0, 4.0)
        teacher_jump = (teacher_parent_y + teacher_child_y).clamp(-4.0, 4.0)
        err = F.smooth_l1_loss(student_jump, teacher_jump, beta=self.beta, reduction="none")
        denom = crossed_phase.sum().clamp_min(1.0)
        return (err * crossed_phase).sum() / denom


class VolatilityHeadLoss(nn.Module):
    """Supervises a lightweight scalar volatility head sigma(s) from the shared SCReLU hidden layer.

    Target: log1p(|Q*(s, a_best) - Q*(s, a_2nd)| * 100) or log1p(|eval_d12 - eval_d0| / 50),
    allowing search.mach to modulate LMR/RFP/Dual-NNUE gating smoothly across all tactical motifs.
    """

    def forward(
        self,
        pred_vol: torch.Tensor,
        target_vol: torch.Tensor,
        weight: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        loss = F.smooth_l1_loss(pred_vol, target_vol, beta=0.2, reduction="none")
        if weight is not None:
            loss = loss * weight
        return loss.mean()


@dataclass
class CompositeWeights:
    hl_gauss: float = 1.0
    scalar_anchor: float = 0.25
    listnet: float = 0.35
    phase_boundary: float = 0.15
    volatility: float = 0.05


class TitanSearchlessHead(nn.Module):
    """Training-time multi-task wrapper on top of Titan's SCReLU hidden activations a in [B, 2, W].

    - Keeps Titan's exact runtime scalar readout (8 buckets x 2 x W -> 1) unchanged for MCHPHSE5 export.
    - Adds a training-only 128-bin HL-Gauss distributional head (free at inference!) and an optional
      1-neuron volatility readout (cost: 1 extra SCReLU dot product = ~0.5% runtime, or omitted).
    """

    def __init__(self, width: int = 2048, buckets: int = 8, num_bins: int = 128):
        super().__init__()
        self.width = width
        self.buckets = buckets
        self.num_bins = num_bins
        # Training-only distributional projection (shared across buckets or per-bucket)
        self.dist_w = nn.Parameter(torch.empty(buckets, 2, width, num_bins).uniform_(-0.01, 0.01))
        self.dist_b = nn.Parameter(torch.zeros(buckets, num_bins))
        # Optional 1-neuron volatility head sigma(s)
        self.vol_w = nn.Parameter(torch.empty(buckets, 2, width).uniform_(-0.01, 0.01))
        self.vol_b = nn.Parameter(torch.zeros(buckets))

    def forward(self, screlu_act: torch.Tensor, bucket_idx: torch.Tensor):
        # screlu_act: [B, 2, W] already squared & clipped in [0, 1]
        dw = self.dist_w[bucket_idx]  # [B, 2, W, 128]
        dist_logits = torch.einsum("bkw,bkwn->bn", screlu_act, dw) + self.dist_b[bucket_idx]
        vw = self.vol_w[bucket_idx]   # [B, 2, W]
        vol = F.softplus((screlu_act * vw).sum(dim=(1, 2)) + self.vol_b[bucket_idx])
        return dist_logits, vol
