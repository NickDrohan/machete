"""Read a coherent Machete brief from Git, even in an old or read-only checkout."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.request import Request, urlopen

REPO = "NickDrohan/machete"
ROOT = Path(__file__).resolve().parent
FILES = ("MACHETE.md", "DECISIONS.md")


def git(*args):
    # No pull, checkout, reset, file updates or credential prompts.
    return subprocess.check_output(
        ["git", *args], cwd=str(ROOT), timeout=20, stderr=subprocess.PIPE,
        env=dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_NO_LAZY_FETCH="1")
    ).decode("utf-8")


def read_url(url):
    req = Request(url, headers={"User-Agent": "Machete-context", "Cache-Control": "no-cache"})
    with urlopen(req, timeout=20) as response:
        return response.read(65537).decode("utf-8")


def current():
    ref = "refs/heads/dev"
    result = git("ls-remote", "--exit-code", "https://github.com/" + REPO + ".git", ref)
    sha, branch = result.strip().split()
    if branch != ref or not re.fullmatch("[0-9a-f]{40}", sha):
        raise ValueError("Unexpected Git reference")
    try:
        texts = [git("show", sha + ":" + name) for name in FILES]
    except (OSError, subprocess.SubprocessError):
        texts = [read_url("https://raw.githubusercontent.com/" + REPO + "/" + sha + "/" + name)
                 for name in FILES]
    return sha, texts


def packet(offline=False):
    if offline:
        revision = "OFFLINE UNVERIFIED local files"
        texts = [(ROOT / name).read_text(encoding="utf-8") for name in FILES]
    else:
        sha, texts = current()
        revision = REPO + " dev " + sha
    if any(not s.startswith("# Machete") or len(s) > 65536 for s in texts):
        raise ValueError("Invalid Machete context")
    return "\n\n".join(["Machete context | " + revision] +
                       [s.strip() for s in texts] + ["End Machete context"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="label local notes as unverified")
    parser.add_argument("--task", help="append a task, or - to read it from stdin")
    parser.add_argument("client", nargs=argparse.REMAINDER,
                        help="after -- supply a client command accepting the prompt as its final argument")
    args = parser.parse_args()
    cmd = args.client[1:] if args.client[:1] == ["--"] else args.client
    if cmd and (args.offline or not args.task or args.client[:1] != ["--"]):
        parser.error("launch requires a live context and --task TASK -- CLIENT ...")
    try:
        text = packet(args.offline)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        parser.exit(1, "Machete context unavailable. No task launched. " + str(error) + "\n")
    if args.task:
        task = sys.stdin.read() if args.task == "-" else args.task
        if not task.strip():
            parser.error("empty task")
        text += "\n\nTask\n" + task
    if cmd:
        return subprocess.call([*cmd, text])
    sys.stdout.buffer.write((text + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
