---
name: weekly-sync
description: Run the Sycamore Wiki weekly sync pipeline (v1) — image and attachment-aware variant of nightly-sync. Downloads inline images and attachments from Freshdesk tickets into 94_FD_Attachments/. Use when user wants a full sync including images, or when running the weekly pipeline.
---

# Weekly Sync (v1)

Same 12-step orchestration as nightly-sync, but uses image- and attachment-aware v1 variants for Freshdesk scripts. Downloads inline images into `94_FD_Attachments/FD-{id}/` and merges existing Markdown files rather than overwriting.

## Command

```bash
cd "$SYCAMORE_WIKI_DIR" && python3 weekly_sync_v1.py [FLAGS]
```

## Pipeline Steps

1. `fetch_fd_tickets_v1.py` — pull FD tickets + inline images & attachments
2. `convert_fd_tickets_v1.py` — JSONL → FD-{id}.md (merge-aware)
3. `fetch_tp_entities.py` — pull new/updated TP entities
4. `fetch_missing_fd_tickets.py` — create FD files referenced in RNs but missing
5. `fetch_missing_tp_ids.py` — create TP files referenced in FD/RN but missing
6. `fetch_tp_missing_fd_tickets.py` — create FD files referenced in TP but missing
7. `link_fd_tp.py` — bidirectional FD ↔ TP links
8. `link_tp_fd_ids.py` — TP → FD via Freshdesk ID custom field
9. `link_tp_relations.py` — TP ↔ TP via Relations API
10. `link_covered_relations.py` — TP ↔ TP via Covered Stories/Bugs sections
11. `link_rn_tickets.py` — Release Notes ↔ FD/TP links
12. `build_product_indexes.py` — rebuild Dataview indexes

## Flags

| Flag | Description |
|------|-------------|
| `--dry-run` | Pass --dry-run to every supporting script (no writes) |
| `--since YYYY-MM-DD` | Override incremental date filter (default: `.last_sync_date` or 7 days ago) |
| `--step N` | Resume from step N after a failure |
| `--no-checkpoint` | Skip writing `.last_sync_date` on completion |

## Examples

```bash
# Normal weekly run (with images)
python3 weekly_sync_v1.py

# Dry run
python3 weekly_sync_v1.py --dry-run

# Resume from step 5 after a failure
python3 weekly_sync_v1.py --step 5
```

## Notes

- Requires `FRESHDESK_API_KEY`, `TP_USERNAME`, `TP_PASSWORD` in environment or `.env`.
- Slower than nightly-sync due to image downloading; run weekly rather than nightly.
- For a lightweight sync without images, use `/nightly-sync` instead.
