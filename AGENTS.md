# Start Machete work here

Before planning or running an experiment, read the current project context. If the task already contains a verified Machete context packet, use its revision. Otherwise run `python3 machete_context.py` from the repository root (Windows `python machete_context.py`). It reads [MACHETE.md](MACHETE.md) and [DECISIONS.md](DECISIONS.md) at one commit on NickDrohan/machete's `dev` branch. It leaves your checkout untouched.

If offline, read both local files and label them unverified. Do not claim a fresh sync or infer permission from old plans. Distinguish the checked-out code, published release, offline baseline and live deployment. Older HANDOFF, competition and roadmap files are historical unless the current task explicitly targets them.

When assigning work to another agent, include the context packet in its initial prompt if it cannot read this workspace. See [startup and verification](CONTEXT.md).
