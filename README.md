
# Sycamore Claude Code Skills

Claude Code skills for the Sycamore Informatics team — wraps the Agentic Diagnosis and Sycamore Wiki Python tools as invokable slash commands.

## Setup

### 1. Set required env vars

Add to your `~/.zshrc` or `~/.bashrc`:

```bash
export SYCAMORE_WIKI_DIR="/path/to/your/Sycamore Wiki"
export AGENTIC_DIAGNOSIS_DIR="/path/to/your/Agentic Diagnosis"
```

### 2. Install skills

Clone this repo and copy (or symlink) the skills into `~/.claude/skills/`:

```bash
git clone https://github.com/milindgandhe-beep/tinker-sft.git ~/sycamore-skills

# Copy skills
cp -r ~/sycamore-skills/diagnose ~/.claude/skills/
cp -r ~/sycamore-skills/batch-diagnose ~/.claude/skills/
cp -r ~/sycamore-skills/nightly-sync ~/.claude/skills/
cp -r ~/sycamore-skills/weekly-sync ~/.claude/skills/
cp -r ~/sycamore-skills/wiki-diagnose ~/.claude/skills/

# Or symlink (changes in repo take effect immediately)
ln -s ~/sycamore-skills/diagnose ~/.claude/skills/diagnose
ln -s ~/sycamore-skills/batch-diagnose ~/.claude/skills/batch-diagnose
ln -s ~/sycamore-skills/nightly-sync ~/.claude/skills/nightly-sync
ln -s ~/sycamore-skills/weekly-sync ~/.claude/skills/weekly-sync
ln -s ~/sycamore-skills/wiki-diagnose ~/.claude/skills/wiki-diagnose
```

### 3. Restart Claude Code

Skills are loaded at session start. Restart to pick up new skills.

---

## Skills

| Skill | Invoke | Description |
|-------|--------|-------------|
| `diagnose` | `/diagnose` | Diagnose a single Freshdesk ticket using the full agentic loop (Claude + 10 tools) |
| `batch-diagnose` | `/batch-diagnose` | Diagnose multiple tickets in parallel, write results to `./results/` |
| `nightly-sync` | `/nightly-sync` | Run the 13-step wiki sync pipeline (FD + TP + links + indexes) |
| `weekly-sync` | `/weekly-sync` | Image-aware wiki sync — downloads FD attachments into `94_FD_Attachments/` |
| `wiki-diagnose` | `/wiki-diagnose` | RAG-based ticket diagnosis using the wiki's ChromaDB indexes |

---

## Requirements

- [Claude Code](https://claude.ai/code) installed
- Python 3.11+
- `uv` (for Agentic Diagnosis skills)
- `.env` files in each project directory with `FRESHDESK_API_KEY`, `BEDROCK_MODEL`, `TP_USERNAME`, `TP_PASSWORD`
