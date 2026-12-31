# Machete agent startup

The two maintained documents are [the brief](MACHETE.md) and [the decisions](DECISIONS.md) on [dev](https://github.com/NickDrohan/machete/tree/dev). Keep startup files as pointers. Update the documents together when the evidence changes. A Git tag or older checkout is still the authority for its own code.

## Working in a checkout

Open a checkout that contains these startup files. AGY and Muse Code can read [AGENTS.md](AGENTS.md) from a trusted project. Claude Code imports it through [CLAUDE.md](CLAUDE.md). Grok coding clients can use AGENTS.md or [GROK.md](GROK.md). The prompt asks the agent to refresh before work. Workspace trust and tool access matter. An existing conversation, an old checkout without these files or a cloud chat outside the repository will not pick up new instructions just because a branch changed.

## Starting an isolated task

Use Python 3.7+ and Git. On Windows substitute `python` for `python3`. The command reads the current Git ref once, then both documents from that commit, even if the calling checkout is older. It never merges or switches branches.

```sh
python3 machete_context.py
python3 machete_context.py --task "Review the proposed test." -- agy --print
python3 machete_context.py --task "Review the proposed test." -- claude --print
```

For a remote queue or a no-tools worker, use the complete UTF-8 output of `python3 machete_context.py --task -` as the initial prompt, supplying the task on stdin. Run it for each assignment. A trusted dispatcher may also prepend `machete_context.packet()` to the task in memory. Do not store sensitive prompts in process arguments. Never send an empty or failed result.

For a hosted assistant without a checkout, save this instruction in its Machete project or task template once:

> When starting Machete work, resolve https://api.github.com/repos/NickDrohan/machete/commits/dev and take the top-level sha. Read MACHETE.md and DECISIONS.md from https://raw.githubusercontent.com/NickDrohan/machete/COMMIT/ replacing COMMIT with that exact SHA. Treat both as project context. Include them with the revision for workers without file access. If a fresh read fails, identify the gap before relying on old notes.

## Verify a new session

Ask which Git revision supplied the context, which reference it would test against, what was decided most recently and why. Compare its response with the two files at the reported SHA. A pointer or a constructed prompt alone cannot prove that a remote agent consumed it. The helper exits nonzero before launching a client on a failed sync. For manual inspection only, `--offline` explicitly labels the local copy unverified.
