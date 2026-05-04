---
name: diagnose
description: Diagnose a Freshdesk support ticket using the agentic diagnosis agent. Use when user wants to diagnose a ticket by ID or raw text, compare cloud vs local backends, or enter interactive chat after diagnosis. Trigger on phrases like "diagnose ticket", "run diagnosis", or when user provides a ticket ID to diagnose.
---

# Diagnose

Run diagnosis on a single Freshdesk support ticket.

## Command

```bash
cd "$AGENTIC_DIAGNOSIS_DIR" && uv run python3 diagnose.py [FLAGS]
```

## Flags

| Flag | Description |
|------|-------------|
| `--id INT` | Fetch ticket by Freshdesk ID (mutually exclusive with --text) |
| `--text "..."` | Use raw ticket text directly (mutually exclusive with --id) |
| `--compare` | Run both Bedrock (cloud) and local Qwen side-by-side |
| `--local` | Use local Ollama (qwen3-fd-expert) instead of Bedrock |
| `--chat` | Enter interactive chat mode after diagnosis |
| `--blind` | Strip conversation replies; diagnose from description only |
| `--quiet` | Suppress status logs |

## Examples

```bash
# Diagnose by ticket ID
uv run python3 diagnose.py --id 12345

# Diagnose raw text, blind mode
uv run python3 diagnose.py --text "Customer reports login failure after upgrade" --blind

# Compare cloud vs local
uv run python3 diagnose.py --id 12345 --compare
```

## Notes

- Requires `.env` in the project directory with `BEDROCK_MODEL`, `AWS_PROFILE`, `FD_API_KEY` etc.
- `--chat` mode is interactive; inform the user it will hold the terminal.
