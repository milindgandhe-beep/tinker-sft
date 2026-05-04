---
name: wiki-diagnose
description: Diagnose a Freshdesk support ticket using RAG over the Sycamore Wiki (historical FD tickets + TP entities) via Claude on Bedrock. Use when user wants to diagnose a ticket from the Wiki project context. Distinct from /diagnose which uses the full agentic loop in Agentic Diagnosis.
---

# Wiki Diagnose

Diagnose a Freshdesk support ticket using semantic search over historical tickets and TargetProcess entities, then Claude on Bedrock to generate ranked hypotheses.

## Command

```bash
cd "$SYCAMORE_WIKI_DIR" && python3 diagnose_ticket.py [FLAGS]
```

## Flags

| Flag | Description |
|------|-------------|
| `--id INT` | Fetch live ticket from Freshdesk by ID |
| `--text "..."` | Use raw ticket text directly |
| `--top-k N` | Number of results per source to retrieve (default: 5) |

## Examples

```bash
# Diagnose by ticket ID
python3 diagnose_ticket.py --id 12345

# Diagnose from pasted text
python3 diagnose_ticket.py --text "Customer reports login failure after upgrade to 6.2"

# Broader retrieval
python3 diagnose_ticket.py --id 12345 --top-k 8
```

## Output

1. Ranked hypotheses of what could be wrong and how to fix it
2. Additional data / logs needed to confirm or rule out each hypothesis
3. Information missing from the ticket to request from the customer

## Notes

- Requires `FRESHDESK_API_KEY` in `.env` for `--id` mode.
- Uses local `fd_chroma_db/` and `tp_chroma_db/` — run `/nightly-sync` first if stale.
- For the full agentic diagnosis loop (10 tools, iterative reasoning), use `/diagnose` from Agentic Diagnosis instead.
