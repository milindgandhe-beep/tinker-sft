---
name: nightly-sync
description: Run the Sycamore Wiki nightly sync pipeline — fetches new Freshdesk tickets and TargetProcess entities, converts them to Markdown, rebuilds cross-links and indexes. Use when user wants to sync the wiki, run the pipeline, or resume a failed sync step.
---

# Nightly Sync

Orchestrates all 13 pipeline steps to bring the Obsidian QMS wiki up-to-date with Freshdesk, TargetProcess, and release notes.

## Command

```bash
cd "$SYCAMORE_WIKI_DIR" && python3 nightly_sync.py [FLAGS]
```

## Pipeline Steps

1. `fetch_fd_tickets.py` — pull new FD tickets from Freshdesk
2. `convert_fd_tickets.py` — convert JSONL → FD-{id}.md
3. `fetch_tp_entities.py` — pull new/updated TP entities
4. `fetch_missing_fd_tickets.py` — create FD files referenced in RNs but missing
5. `fetch_missing_tp_ids.py` — create TP files referenced in FD/RN but missing
6. `fetch_tp_missing_fd_tickets.py` — create FD files referenced in TP but missing
7. `link_fd_tp.py` — bidirectional FD ↔ TP links
8. `link_tp_fd_ids.py` — TP → FD via Freshdesk ID custom field
9. `link_tp_relations.py` — TP ↔ TP via Relations API
10. `link_covered_relations.py` — TP ↔ TP via Covered Stories/Bugs sections
11. `link_rn_tickets.py` — Release Notes ↔ FD/TP links
12. `link_fd_pc.py` — bidirectional FD ↔ Problem Category links
13. `build_product_indexes.py` — rebuild Dataview indexes

## Flags

| Flag | Description |
|------|-------------|
| `--dry-run` | Pass --dry-run to every supporting script (no writes) |
| `--since YYYY-MM-DD` | Override incremental date filter (default: `.last_sync_date` or 7 days ago) |
| `--step N` | Resume from step N after a failure |
| `--no-checkpoint` | Skip writing `.last_sync_date` on completion |

## Examples

```bash
# Normal nightly run
python3 nightly_sync.py

# Dry run to preview what would change
python3 nightly_sync.py --dry-run

# Resume from step 7 after a failure
python3 nightly_sync.py --step 7

# Backfill from a specific date
python3 nightly_sync.py --since 2025-04-01
```

## Notes

- Requires `FRESHDESK_API_KEY`, `TP_USERNAME`, `TP_PASSWORD` in environment or `.env`.
- Records last successful sync date in `.last_sync_date` (used for incremental fetches).
- For image-aware sync (downloads FD attachments), use `/weekly-sync` instead.
