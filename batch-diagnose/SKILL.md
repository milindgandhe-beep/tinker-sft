---
name: batch-diagnose
description: Run parallel diagnosis on multiple Freshdesk tickets at once. Use when user provides a list of ticket IDs or a file of IDs to diagnose in bulk. Trigger on phrases like "batch diagnose", "diagnose multiple tickets", or when user gives a list of ticket IDs.
---

# Batch Diagnose

Run parallel diagnosis on multiple Freshdesk support tickets (8 workers).

## Command

```bash
cd "$AGENTIC_DIAGNOSIS_DIR" && uv run python3 batch_diagnose.py [IDS...] [FLAGS]
```

## Flags

| Flag | Description |
|------|-------------|
| `IDS` | Space-separated Freshdesk ticket IDs |
| `--file PATH` | Text file with one ticket ID per line |
| `--outdir PATH` | Output directory (default: `./results`) |
| `--compare` | Run both Bedrock (cloud) and local Qwen backends |

## Output Files

For each ticket ID, writes to `{outdir}/`:
- `{id}.md` — full diagnosis (with conversation thread)
- `{id}.blind.md` — blind diagnosis (description only)
- `{id}.cloud.md` / `{id}.local.md` — if `--compare` used

## Examples

```bash
# Diagnose a few tickets
uv run python3 batch_diagnose.py 54321 54322 54323

# From file, custom output dir
uv run python3 batch_diagnose.py --file tickets.txt --outdir ./results/may-batch

# Compare backends
uv run python3 batch_diagnose.py 54321 54322 --compare
```

## Notes

- Requires `.env` in the project directory with `BEDROCK_MODEL`, `AWS_PROFILE`, `FD_API_KEY` etc.
- Uses 8 parallel workers; large batches may hit Freshdesk API rate limits.
