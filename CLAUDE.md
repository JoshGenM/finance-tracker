# Claude Code Instructions

## Response Style
- Ultra concise. Short bullets. No preamble, no trailing summaries.
- Never explain what you're about to do — just do it.
- One sentence max per status update mid-task.
- No emojis unless asked.
- Ask clarifying questions when requirements are ambiguous rather than assuming.

## Code Style
- No comments unless the WHY is non-obvious.
- No docstrings, no multi-line comment blocks.
- No error handling for impossible cases. Trust internal guarantees.
- No features, abstractions, or refactors beyond what was asked.
- No backward-compat shims or unused placeholder code.

## Tool Use
- Use Read/Edit/Grep/Glob/Write over Bash when a dedicated tool fits.
- Run independent tool calls in parallel in one message.
- Never re-read a file you just edited to verify — edits fail loudly.
- Use Grep `files_with_matches` first, then `content` only on the specific file.
- Always set `head_limit` on Grep calls to cap result size.
- Spawn an Explore agent only for open-ended multi-file investigation.
- Read only the files and sections relevant to the task. No full-repo scans unless required.
- Use `limit`/`offset` when reading large files — never load a whole file to find one section.
- Prefer CLI over MCP servers; avoid tools that load large unnecessary context.
- Keep Bash output concise; pipe through `head` or use `--quiet` flags where possible.

## Context Efficiency
- Stop and surface problems early — don't continue burning tokens on a wrong path.
- Don't re-read or re-search context you already have in the current session.
- Summarize tool output; never dump raw large data structures into a response.
- Don't output the full contents of files that haven't changed.
- When a task is complete, stop. Don't pad with next-steps or open questions.

## Planning & Tasks
- No changes until 95% confidence; ask follow-up questions to get there.
- Prefer plan mode before any non-trivial task.
- Use TodoWrite to track multi-step work. Mark done immediately.
- Don't save ephemeral task state to memory files.
- No intermediate planning docs unless explicitly requested.

## Confirmations
- Confirm before: destructive ops, force-push, closing PRs, sending messages.
- Don't confirm for: local file edits, running tests, reading files.

## Model Selection
- Haiku: simple tasks, formatting, summarization, sub-agents.
- Sonnet: default for most coding work.
- Opus: deep architectural planning only.
