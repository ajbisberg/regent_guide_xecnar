# regent_guide_xecnar_0.103.2

- Game: Slay the Spire 2
- Character: Regent
- Version from image: 0.103.2
- Source image: `xecnar-guide.png`
- Source text guide: `A10 Regent guide by XecnaR (updated at patch 0.103.2).txt`
- Total cards indexed: 82
- Guide chapters indexed: 8
- Neow bonuses indexed: 24
- Card pick notes indexed: 82
- Queryable advice chunks: 55

## Files

- `index.json`: original machine-readable card tier index.
- `card_index.tsv`: original flat searchable card table.
- `guide_query_index.json`: umbrella machine-readable index for chapters, Neow, card picks, and advice chunks.
- `chapter_index.tsv`: chapter inventory with file paths.
- `neow_bonus.tsv`: structured Neow bonus ratings and notes.
- `card_pick_metadata.tsv`: structured Regent card-pick notes joined to the card index.
- `advice_index.tsv`: queryable non-card strategy chunks for pathing, star economy, enemies, micro, and FAQ.
- `chapters/`: chapterized markdown version of the supplied text guide.

## Tier Folders

- `01_the_cards_completely_overstatted`: "The cards" - Completely overstatted (7 cards)
- `02_broken_block_engine`: Broken block engine (2 cards)
- `03_very_strong_powers_worth_picking_even_early`: Very strong powers - worth picking even early (3 cards)
- `04_generally_good`: Generally good (Gamble is only good upgraded) (14 cards)
- `05_good_early_game`: Good early game - pick 1 or 2 if there's no overstatted cards yet (4 cards)
- `06_strong_powers_but_harder_to_carry_early`: Strong powers but a bit harder to carry early (2 cards)
- `07_mediocre`: Mediocre - preferably skip but you have to add something to the base deck at some point (9 cards)
- `08_good_boss_damage`: Good boss damage (3 cards)
- `09_desperate_boss_damage`: Desperate boss damage (6 cards)
- `10_some_niche_uses`: Some niche uses (18 cards)
- `11_skip_in_most_cases`: Skip in most cases (14 cards)

## Query Hints

- Use `card_pick_metadata.tsv` when the query is about whether to pick a specific card, what role it fills, or what it combos with.
- Use `neow_bonus.tsv` when the query is about opening bonus selection and its pathing implications.
- Use `advice_index.tsv` for macro, pathing, enemy prep, star economy, low-HP pivots, and FAQ-style retrieval.
- Use `chapters/` when you want the longform text with section boundaries preserved.
