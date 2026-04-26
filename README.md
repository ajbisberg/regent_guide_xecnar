# Slay the Spire 2 Notes

Personal knowledge-base notes for Slay the Spire 2, currently focused on XecnaR's Regent guide for patch 0.103.2.

The main artifact is a structured Regent guide under `regent_guide_xecnar_0.103.2/`. It converts source image/text assets into markdown, TSV, and JSON files that are easier to search, query, and reuse.

## Contents

- `regent_guide_xecnar_0.103.2/`: generated Regent knowledge base for Slay the Spire 2 patch 0.103.2.
- `assets/`: source files and screenshots used to build or verify the guide.
- `scripts/`: Python scripts for building the base card index and updating it from the longform text guide.
- `prompts/`: task prompts used to guide knowledge-base updates.
- `AGENTS.md`: local working instructions for Codex/agent workflows in this repo.

## Regent Guide

Start with `regent_guide_xecnar_0.103.2/README.md` for the detailed guide inventory.

Useful files:

- `regent_guide_xecnar_0.103.2/card_index.tsv`: flat searchable card table.
- `regent_guide_xecnar_0.103.2/card_pick_metadata.tsv`: card-pick notes joined to each card.
- `regent_guide_xecnar_0.103.2/neow_bonus.tsv`: structured Neow bonus ratings and notes.
- `regent_guide_xecnar_0.103.2/advice_index.tsv`: queryable strategy chunks for macro, pathing, enemies, micro, and FAQ.
- `regent_guide_xecnar_0.103.2/guide_query_index.json`: machine-readable umbrella index.
- `regent_guide_xecnar_0.103.2/chapters/`: longform markdown chapters split from the source text guide.

## Query Hints

- Use `card_pick_metadata.tsv` for "should I pick this card?" questions.
- Use `neow_bonus.tsv` for starting bonus evaluation and pathing implications.
- Use `advice_index.tsv` for broader strategy retrieval, including Act 1 planning, star economy, dangerous enemies, and common mistakes.
- Use `chapters/` when you want the original longform explanation with section boundaries preserved.
- Use `index.json` or `card_index.tsv` when you only need card stats, tier placement, rarity, type, costs, tags, or file paths.

## Regenerating

The scripts only use the Python standard library. In this repo, prefer running Python through the `codex` conda environment:

```powershell
conda run -n codex python .\scripts\build_regent_guide.py
```

Then update the generated guide with the longform source text:

```powershell
conda run -n codex python .\scripts\update_kb_from_txt.py .\regent_guide_xecnar_0.103.2 ".\assets\A10 Regent guide by XecnaR (updated at patch 0.103.2).txt"
```

`build_regent_guide.py` recreates the base card tier index from hardcoded card data. `update_kb_from_txt.py` parses the longform guide into chapters and query indexes.

## Source Notes

This repo contains derived notes and indexes for local search and analysis. The Regent guide material is based on XecnaR's A10 Regent guide and patch 0.103.2 tier-list/source assets stored in `assets/`.
