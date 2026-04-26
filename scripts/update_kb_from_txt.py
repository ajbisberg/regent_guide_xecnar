from __future__ import annotations

import argparse
import csv
import json
import re
from datetime import date
from pathlib import Path


SECTION_ORDER = [
    ("neow_bonus", "Neow bonus (Analysis is only for Regent, some ideas can be generally true but not all of them):"),
    ("regent_cards", "Regent cards:"),
    ("act_1_macro", "Act 1 macro with pathing examples:"),
    ("star_economy", "Star Economy and how to build your deck to be more consistent:"),
    ("dangerous_enemies", "Dangerous enemies that need to be respected and prepared for:"),
    ("micro_mistakes", "Common (?) micro mistakes:"),
    ("faqs", "FAQs:"),
]

CHAPTER_FILES = [
    ("01_intro_and_macro.md", "Intro and Macro Plan"),
    ("02_neow_bonus.md", "Neow Bonus"),
    ("03_card_evaluations.md", "Card Evaluations"),
    ("04_act_1_macro_and_pathing.md", "Act 1 Macro and Pathing"),
    ("05_star_economy.md", "Star Economy"),
    ("06_dangerous_enemies.md", "Dangerous Enemies"),
    ("07_micro_mistakes.md", "Micro Mistakes"),
    ("08_faq.md", "FAQ"),
]

NEOW_CATEGORIES = ("Very good", "Pickable", "Bad", "Unpickable")

ADVICE_TAG_RULES = {
    "act_1": ["act 1", "hallway", "hallways", "waterfall giant", "advanced hallway"],
    "act_2": ["act 2", "underdocks", "entomancer", "decimillipede"],
    "act_3": ["act 3", "knights", "boss gauntlet", "test subject"],
    "aoe": ["aoe", "all enemies", "multi", "decimillipede", "gardeners"],
    "block": ["block", "child of the stars", "pillar of creation", "full block", "block engine"],
    "boss_damage": ["boss damage", "boss solution", "boss fights", "boss output"],
    "card_creation": ["card creation", "colorless card", "colorless cards", "create", "created"],
    "draw_order": ["draw order", "draw orders", "draw badly", "reshuffle"],
    "elite": ["elite", "elites"],
    "enemy_matchup": ["parasite", "vantom", "fysh", "decimillipede", "entomancer", "insatiable", "knights"],
    "faq": ["q:", "i read the guide", "why do you", "what do i do"],
    "gold": ["gold", "shop", "buy", "relics are cheap"],
    "low_hp": ["low hp", "fairly low hp", "rest", "possible death", "hp buffer"],
    "macro": ["overall macro", "snowball", "starter deck", "farm", "take a lot of fights"],
    "micro": ["micro mistakes", "playing", "floating 2 energy"],
    "neow": ["neow", "transform", "remove", "winged boots", "curse for", "150 gold"],
    "pathing": ["path", "pathing", "pivot", "shop", "fire", "event", "hallway"],
    "potion": ["potion", "potions", "power pot", "attack potion", "block potion"],
    "relic": ["relic", "relics", "kifuda", "meal ticket", "frozen egg", "miniature cannon", "meat on the bone", "winged boots"],
    "star_economy": ["star gen", "star generation", "stars", "star payoff", "star debt", "star neutral"],
    "status_hate": ["status", "statuses", "infections", "wounds", "beckons", "dazed"],
    "synergy": ["synergy", "combo", "works with", "strong with", "good with"],
    "transform": ["transform", "transformed", "transforming"],
}

RELIC_NAMES = [
    "Akabeko",
    "Brilliant Scarf",
    "Bronze Scales",
    "Festive Popper",
    "Frozen Egg",
    "Kifuda",
    "Meal Ticket",
    "Meat on the Bone",
    "Miniature Cannon",
    "Music Box",
    "Pael's Eye",
    "Pocketwatch",
    "Prep Time",
    "Touch of Insanity",
    "Winged Boots",
]

ENEMY_NAMES = [
    "Phrog Parasite",
    "Vantom",
    "Soul Fysh",
    "Decimillipede",
    "Entomancer",
    "The Insatiable",
    "Knights",
]

POTION_NAMES = [
    "Attack potion",
    "Block potion",
    "Explosive potion",
    "Gigantification potion",
    "Power potion",
    "Thorns potions",
]


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return slug or "item"


def normalize_name(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def write_tsv(path: Path, rows: list[dict], columns: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, delimiter="\t")
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row.get(column, "") for column in columns})


def clean_source_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.lstrip("\ufeff")
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    text = text.replace("\xa0", " ")
    text = re.sub(r"\n[ \t]+\n", "\n\n", text)
    text = re.sub(r"\n_{8,}\n", "\n\n", text)
    return text.strip() + "\n"


def split_paragraphs(text: str) -> list[str]:
    paragraphs = []
    for chunk in re.split(r"\n\s*\n+", text.strip()):
        chunk = "\n".join(line.rstrip() for line in chunk.splitlines()).strip()
        if not chunk:
            continue
        if not re.search(r"[A-Za-z0-9]", chunk):
            continue
        paragraphs.append(chunk)
    return paragraphs


def find_sections(text: str) -> dict[str, str]:
    positions: list[tuple[str, int, str]] = []
    for key, marker in SECTION_ORDER:
        idx = text.find(marker)
        if idx == -1:
            raise ValueError(f"Could not find section marker: {marker}")
        positions.append((key, idx, marker))
    positions.sort(key=lambda item: item[1])

    sections: dict[str, str] = {}
    first_key, first_idx, _ = positions[0]
    sections["intro_and_macro"] = text[:first_idx].strip()
    for index, (key, start, marker) in enumerate(positions):
        end = positions[index + 1][1] if index + 1 < len(positions) else len(text)
        body = text[start:end].strip()
        sections[key] = body
    if not sections["intro_and_macro"]:
        sections["intro_and_macro"] = ""
    return sections


def extract_entities(text: str, entity_names: list[str]) -> list[str]:
    normalized_text = normalize_name(text)
    found: list[str] = []
    for entity in entity_names:
        if normalize_name(entity) in normalized_text:
            found.append(entity)
    return sorted(set(found), key=str.lower)


def infer_tags(text: str, extra_tags: list[str] | None = None) -> list[str]:
    lowered = text.lower()
    tags = set(extra_tags or [])
    for tag, needles in ADVICE_TAG_RULES.items():
        if any(needle in lowered for needle in needles):
            tags.add(tag)
    return sorted(tags)


def normalize_card_name(raw_name: str, cards_by_key: dict[str, dict]) -> str | None:
    key = normalize_name(raw_name)
    if key in cards_by_key:
        return cards_by_key[key]["name"]
    return None


def parse_neow_section(text: str) -> tuple[list[dict], str]:
    paragraphs = split_paragraphs(text)
    current_category = ""
    category_lists: dict[str, list[str]] = {}
    bonuses: list[dict] = []
    for paragraph in paragraphs[1:]:
        first_line = paragraph.splitlines()[0]
        category_match = re.match(r"^(Very good|Pickable|Bad|Unpickable):\s*(.+)$", first_line)
        if category_match:
            current_category = category_match.group(1)
            listed = [item.strip() for item in category_match.group(2).split(",") if item.strip()]
            category_lists[current_category] = listed
            continue
        entry_match = re.match(r"^([^:\n]+):\s*(.+)$", first_line)
        if not entry_match or not current_category:
            continue
        name = entry_match.group(1).strip()
        notes = paragraph[len(first_line):].strip()
        if notes:
            notes = entry_match.group(2).strip() + ("\n" + notes if notes else "")
        else:
            notes = entry_match.group(2).strip()
        bonus_text = notes.replace("\n", " ").strip()
        bonuses.append(
            {
                "name": name,
                "category": current_category,
                "listed_with_category": ", ".join(category_lists.get(current_category, [])),
                "notes": bonus_text,
                "entities": ", ".join(extract_entities(bonus_text, RELIC_NAMES + POTION_NAMES + ENEMY_NAMES)),
                "tags": ",".join(infer_tags(f"{name} {current_category} {bonus_text}", ["neow"])),
            }
        )

    lines = [
        "# Neow Bonus",
        "",
        "Guide section broken into categories and individual bonus notes for queryable retrieval.",
        "",
    ]
    grouped: dict[str, list[dict]] = {category: [] for category in NEOW_CATEGORIES}
    for bonus in bonuses:
        grouped[bonus["category"]].append(bonus)
    for category in NEOW_CATEGORIES:
        lines.append(f"## {category}")
        lines.append("")
        if category in category_lists:
            lines.append(f"- Listed bonuses: {', '.join(category_lists[category])}")
            lines.append("")
        for bonus in grouped.get(category, []):
            lines.append(f"### {bonus['name']}")
            lines.append("")
            lines.append(bonus["notes"])
            lines.append("")
    return bonuses, "\n".join(lines)


def card_pick_bucket(tier_folder: str) -> str:
    mapping = {
        "01_the_cards_completely_overstatted": "autopick",
        "02_broken_block_engine": "premium_block_engine",
        "03_very_strong_powers_worth_picking_even_early": "premium_power",
        "04_generally_good": "generally_good",
        "05_good_early_game": "early_game_pick",
        "06_strong_powers_but_harder_to_carry_early": "strong_but_heavy_early",
        "07_mediocre": "filler",
        "08_good_boss_damage": "boss_solution",
        "09_desperate_boss_damage": "desperate_boss_solution",
        "10_some_niche_uses": "situational",
        "11_skip_in_most_cases": "usually_skip",
    }
    return mapping.get(tier_folder, "other")


def parse_card_section(text: str, cards: list[dict]) -> tuple[list[dict], str]:
    intro, _, evaluations = text.partition("Detailed evaluations:")
    intro_paragraphs = split_paragraphs(intro)
    evaluation_paragraphs = split_paragraphs(evaluations)

    cards_by_key = {normalize_name(card["name"]): card for card in cards}
    card_rows: list[dict] = []
    notes_by_name: dict[str, str] = {}

    for paragraph in evaluation_paragraphs:
        first_line = paragraph.splitlines()[0]
        if ":" not in first_line:
            continue
        raw_name, first_body = first_line.split(":", 1)
        canonical_name = normalize_card_name(raw_name.strip(), cards_by_key)
        if not canonical_name:
            continue
        rest = paragraph[len(first_line):].strip()
        body = first_body.strip()
        if rest:
            body = f"{body}\n{rest}"
        body = body.replace("\n", " ").strip()
        notes_by_name[canonical_name] = body

    for card in cards:
        note = notes_by_name.get(card["name"], "")
        tags = infer_tags(f"{card['name']} {note}", [tag for tag in card.get("tags", []) if tag])
        row = {
            "name": card["name"],
            "tier": card["tier"],
            "tier_folder": card["tier_folder"],
            "rarity": card["rarity"],
            "type": card["type"],
            "energy_cost": card["energy_cost"],
            "star_cost": "" if card["star_cost"] is None else card["star_cost"],
            "pick_bucket": card_pick_bucket(card["tier_folder"]),
            "block_role": "yes" if "block" in tags or "block engine" in note.lower() else "no",
            "aoe_role": "yes" if "aoe" in tags or "all enemies" in note.lower() else "no",
            "boss_damage_role": "yes" if "boss_damage" in tags or "boss damage" in note.lower() else "no",
            "speculative_pick": "yes" if "speculative" in note.lower() or "carry speculatively" in note.lower() else "no",
            "entities": ", ".join(
                extract_entities(
                    note,
                    [other["name"] for other in cards if other["name"] != card["name"]] + RELIC_NAMES + ENEMY_NAMES + POTION_NAMES,
                )
            ),
            "tags": ",".join(tags),
            "guide_evaluation": note,
            "file": card["file"],
        }
        card_rows.append(row)

    lines = [
        "# Card Evaluations",
        "",
        "## Intro",
        "",
    ]
    for paragraph in intro_paragraphs[1:]:
        lines.append(paragraph)
        lines.append("")
    lines.extend(["## Detailed Evaluations", ""])
    for row in card_rows:
        lines.append(f"### {row['name']}")
        lines.append("")
        lines.append(row["guide_evaluation"] or "No explicit note was parsed from the source guide.")
        lines.append("")
    return card_rows, "\n".join(lines)


def parse_enemy_section(text: str) -> tuple[list[dict], str]:
    lines = [line.rstrip() for line in text.splitlines()]
    entries: list[dict] = []
    intro_lines: list[str] = []
    current_name = ""
    current_bullets: list[str] = []
    in_intro = True

    for raw_line in lines[1:]:
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("* "):
            bullet = line[2:].strip()
            if current_name:
                current_bullets.append(bullet)
            elif in_intro:
                intro_lines.append(bullet)
            continue
        if re.fullmatch(r"[A-Za-z0-9' -]+", line):
            if current_name:
                entries.append({"name": current_name, "bullets": current_bullets[:]})
            current_name = line
            current_bullets = []
            in_intro = False
            continue
        if in_intro:
            intro_lines.append(line)

    if current_name:
        entries.append({"name": current_name, "bullets": current_bullets[:]})

    rows: list[dict] = []
    for entry in entries:
        threat = entry["bullets"][0] if entry["bullets"] else ""
        solutions = ""
        planning = []
        for bullet in entry["bullets"][1:]:
            if bullet.lower().startswith("potential solutions:"):
                solutions = bullet.split(":", 1)[1].strip()
            else:
                planning.append(bullet)
        full_text = " ".join(entry["bullets"])
        rows.append(
            {
                "id": slugify(entry["name"]),
                "chapter": "dangerous_enemies",
                "subsection": entry["name"],
                "kind": "enemy",
                "title": entry["name"],
                "tags": ",".join(infer_tags(full_text, ["enemy_matchup"])),
                "entities": ", ".join(extract_entities(full_text, RELIC_NAMES + POTION_NAMES)),
                "text": full_text,
                "source_file": "chapters/06_dangerous_enemies.md",
                "threat_summary": threat,
                "potential_solutions": solutions,
                "planning_note": " ".join(planning).strip(),
            }
        )

    chapter_lines = [
        "# Dangerous Enemies",
        "",
        "## Overview",
        "",
        " ".join(intro_lines).strip() or "This section calls out fights that need explicit preparation.",
        "",
    ]
    for row in rows:
        chapter_lines.append(f"## {row['title']}")
        chapter_lines.append("")
        if row["threat_summary"]:
            chapter_lines.append(f"- Threat: {row['threat_summary']}")
        if row["potential_solutions"]:
            chapter_lines.append(f"- Potential solutions: {row['potential_solutions']}")
        if row["planning_note"]:
            chapter_lines.append(f"- Planning note: {row['planning_note']}")
        chapter_lines.append("")
    return rows, "\n".join(chapter_lines)


def parse_micro_section(text: str) -> tuple[list[dict], str]:
    bullets = [line[2:].strip() for line in text.splitlines() if line.strip().startswith("* ")]
    rows = []
    for index, bullet in enumerate(bullets, start=1):
        rows.append(
            {
                "id": f"micro_{index:02d}",
                "chapter": "micro_mistakes",
                "subsection": "Common mistakes",
                "kind": "micro_mistake",
                "title": f"Micro mistake {index}",
                "tags": ",".join(infer_tags(bullet, ["micro"])),
                "entities": ", ".join(extract_entities(bullet, RELIC_NAMES + ENEMY_NAMES + POTION_NAMES)),
                "text": bullet,
                "source_file": "chapters/07_micro_mistakes.md",
            }
        )
    chapter_lines = [
        "# Micro Mistakes",
        "",
        "## Common mistakes",
        "",
    ]
    for bullet in bullets:
        chapter_lines.append(f"- {bullet}")
    return rows, "\n".join(chapter_lines)


def parse_faq_section(text: str) -> tuple[list[dict], str]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    faq_rows: list[dict] = []
    current_question = ""
    answer_lines: list[str] = []
    for line in lines[1:]:
        if line.startswith("* Q:"):
            if current_question:
                faq_rows.append(
                    {
                        "id": slugify(current_question),
                        "chapter": "faqs",
                        "subsection": "FAQ",
                        "kind": "faq",
                        "title": current_question,
                        "tags": ",".join(infer_tags(current_question + " " + " ".join(answer_lines), ["faq"])),
                        "entities": "",
                        "text": " ".join(answer_lines).strip(),
                        "source_file": "chapters/08_faq.md",
                    }
                )
            current_question = line[len("* Q:") :].strip()
            answer_lines = []
        elif line.startswith("* "):
            answer_lines.append(line[2:].strip())
    if current_question:
        faq_rows.append(
            {
                "id": slugify(current_question),
                "chapter": "faqs",
                "subsection": "FAQ",
                "kind": "faq",
                "title": current_question,
                "tags": ",".join(infer_tags(current_question + " " + " ".join(answer_lines), ["faq"])),
                "entities": "",
                "text": " ".join(answer_lines).strip(),
                "source_file": "chapters/08_faq.md",
            }
        )

    chapter_lines = [
        "# FAQ",
        "",
    ]
    for row in faq_rows:
        chapter_lines.append(f"## {row['title']}")
        chapter_lines.append("")
        chapter_lines.append(row["text"])
        chapter_lines.append("")
    return faq_rows, "\n".join(chapter_lines)


def paragraph_rows(section_key: str, chapter_file: str, title: str, text: str, skip_first: bool = True) -> list[dict]:
    paragraphs = split_paragraphs(text)
    if skip_first and paragraphs:
        paragraphs = paragraphs[1:]
    rows = []
    for index, paragraph in enumerate(paragraphs, start=1):
        rows.append(
            {
                "id": f"{section_key}_{index:02d}",
                "chapter": section_key,
                "subsection": title,
                "kind": "advice",
                "title": f"{title} {index}",
                "tags": ",".join(infer_tags(paragraph)),
                "entities": ", ".join(extract_entities(paragraph, RELIC_NAMES + ENEMY_NAMES + POTION_NAMES)),
                "text": paragraph.replace("\n", " ").strip(),
                "source_file": chapter_file,
            }
        )
    return rows


def render_simple_chapter(title: str, text: str) -> str:
    paragraphs = split_paragraphs(text)
    lines = [f"# {title}", ""]
    if paragraphs and paragraphs[0].endswith(":"):
        paragraphs = paragraphs[1:]
    for paragraph in paragraphs:
        lines.append(paragraph)
        lines.append("")
    return "\n".join(lines)


def build_readme(
    folder_name: str,
    source_name: str,
    base_index: dict,
    chapter_rows: list[dict],
    neow_rows: list[dict],
    card_rows: list[dict],
    advice_rows: list[dict],
) -> str:
    metadata = base_index["metadata"]
    tier_rows = base_index["tiers"]
    lines = [
        f"# {folder_name}",
        "",
        f"- Game: {metadata['game']}",
        f"- Character: {metadata['character']}",
        f"- Version from image: {metadata['version']}",
        f"- Source image: `{metadata['source_image']}`",
        f"- Source text guide: `{source_name}`",
        f"- Total cards indexed: {metadata['card_count']}",
        f"- Guide chapters indexed: {len(chapter_rows)}",
        f"- Neow bonuses indexed: {len(neow_rows)}",
        f"- Card pick notes indexed: {len(card_rows)}",
        f"- Queryable advice chunks: {len(advice_rows)}",
        "",
        "## Files",
        "",
        "- `index.json`: original machine-readable card tier index.",
        "- `card_index.tsv`: original flat searchable card table.",
        "- `guide_query_index.json`: umbrella machine-readable index for chapters, Neow, card picks, and advice chunks.",
        "- `chapter_index.tsv`: chapter inventory with file paths.",
        "- `neow_bonus.tsv`: structured Neow bonus ratings and notes.",
        "- `card_pick_metadata.tsv`: structured Regent card-pick notes joined to the card index.",
        "- `advice_index.tsv`: queryable non-card strategy chunks for pathing, star economy, enemies, micro, and FAQ.",
        "- `chapters/`: chapterized markdown version of the supplied text guide.",
        "",
        "## Tier Folders",
        "",
    ]
    for tier in tier_rows:
        lines.append(f"- `{tier['folder']}`: {tier['name']} ({tier['card_count']} cards)")
    lines.extend(
        [
            "",
            "## Query Hints",
            "",
            "- Use `card_pick_metadata.tsv` when the query is about whether to pick a specific card, what role it fills, or what it combos with.",
            "- Use `neow_bonus.tsv` when the query is about opening bonus selection and its pathing implications.",
            "- Use `advice_index.tsv` for macro, pathing, enemy prep, star economy, low-HP pivots, and FAQ-style retrieval.",
            "- Use `chapters/` when you want the longform text with section boundaries preserved.",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", help="Knowledge base folder to update.")
    parser.add_argument("source_file", help="Text file to index into the knowledge base.")
    args = parser.parse_args()

    kb_dir = Path(args.folder)
    source_path = Path(args.source_file)
    if not kb_dir.exists():
        raise FileNotFoundError(f"Knowledge base folder not found: {kb_dir}")
    if not source_path.exists():
        raise FileNotFoundError(f"Source text file not found: {source_path}")

    base_index_path = kb_dir / "index.json"
    if not base_index_path.exists():
        raise FileNotFoundError(f"Expected base card index at: {base_index_path}")

    base_index = json.loads(base_index_path.read_text(encoding="utf-8"))
    cards = base_index.get("cards", [])
    source_text = clean_source_text(source_path.read_text(encoding="utf-8"))
    sections = find_sections(source_text)

    chapters_dir = kb_dir / "chapters"
    chapter_rows = []

    intro_title = CHAPTER_FILES[0][1]
    intro_markdown = render_simple_chapter(intro_title, sections["intro_and_macro"])
    write_text(chapters_dir / CHAPTER_FILES[0][0], intro_markdown)
    chapter_rows.append(
        {
            "chapter_id": "01",
            "title": intro_title,
            "source_heading": "Preface and The overall macro idea",
            "file": f"chapters/{CHAPTER_FILES[0][0]}",
            "topics": "macro,early_game,neow",
        }
    )

    neow_rows, neow_markdown = parse_neow_section(sections["neow_bonus"])
    write_text(chapters_dir / CHAPTER_FILES[1][0], neow_markdown)
    chapter_rows.append(
        {
            "chapter_id": "02",
            "title": CHAPTER_FILES[1][1],
            "source_heading": SECTION_ORDER[0][1],
            "file": f"chapters/{CHAPTER_FILES[1][0]}",
            "topics": "neow,opening,pathing",
        }
    )

    card_rows, card_markdown = parse_card_section(sections["regent_cards"], cards)
    write_text(chapters_dir / CHAPTER_FILES[2][0], card_markdown)
    chapter_rows.append(
        {
            "chapter_id": "03",
            "title": CHAPTER_FILES[2][1],
            "source_heading": SECTION_ORDER[1][1],
            "file": f"chapters/{CHAPTER_FILES[2][0]}",
            "topics": "cards,picks,synergies",
        }
    )

    act1_markdown = render_simple_chapter(CHAPTER_FILES[3][1], sections["act_1_macro"])
    write_text(chapters_dir / CHAPTER_FILES[3][0], act1_markdown)
    chapter_rows.append(
        {
            "chapter_id": "04",
            "title": CHAPTER_FILES[3][1],
            "source_heading": SECTION_ORDER[2][1],
            "file": f"chapters/{CHAPTER_FILES[3][0]}",
            "topics": "act_1,pathing,potions,shops",
        }
    )

    star_markdown = render_simple_chapter(CHAPTER_FILES[4][1], sections["star_economy"])
    write_text(chapters_dir / CHAPTER_FILES[4][0], star_markdown)
    chapter_rows.append(
        {
            "chapter_id": "05",
            "title": CHAPTER_FILES[4][1],
            "source_heading": SECTION_ORDER[3][1],
            "file": f"chapters/{CHAPTER_FILES[4][0]}",
            "topics": "stars,consistency,deckbuilding",
        }
    )

    enemy_rows, enemy_markdown = parse_enemy_section(sections["dangerous_enemies"])
    write_text(chapters_dir / CHAPTER_FILES[5][0], enemy_markdown)
    chapter_rows.append(
        {
            "chapter_id": "06",
            "title": CHAPTER_FILES[5][1],
            "source_heading": SECTION_ORDER[4][1],
            "file": f"chapters/{CHAPTER_FILES[5][0]}",
            "topics": "enemies,matchups,preparation",
        }
    )

    micro_rows, micro_markdown = parse_micro_section(sections["micro_mistakes"])
    write_text(chapters_dir / CHAPTER_FILES[6][0], micro_markdown)
    chapter_rows.append(
        {
            "chapter_id": "07",
            "title": CHAPTER_FILES[6][1],
            "source_heading": SECTION_ORDER[5][1],
            "file": f"chapters/{CHAPTER_FILES[6][0]}",
            "topics": "micro,execution,combat",
        }
    )

    faq_rows, faq_markdown = parse_faq_section(sections["faqs"])
    write_text(chapters_dir / CHAPTER_FILES[7][0], faq_markdown)
    chapter_rows.append(
        {
            "chapter_id": "08",
            "title": CHAPTER_FILES[7][1],
            "source_heading": SECTION_ORDER[6][1],
            "file": f"chapters/{CHAPTER_FILES[7][0]}",
            "topics": "faq,troubleshooting",
        }
    )

    chapter_readme_lines = [
        "# Chapters",
        "",
        "Longform markdown version of the supplied text guide, split into stable sections.",
        "",
    ]
    for row in chapter_rows:
        chapter_readme_lines.append(f"- `{row['file'].split('/', 1)[1]}`: {row['title']} ({row['topics']})")
    write_text(chapters_dir / "README.md", "\n".join(chapter_readme_lines))

    advice_rows = []
    advice_rows.extend(paragraph_rows("intro_and_macro", "chapters/01_intro_and_macro.md", "Intro and Macro", sections["intro_and_macro"], skip_first=False))
    advice_rows.extend(paragraph_rows("act_1_macro", "chapters/04_act_1_macro_and_pathing.md", "Act 1 macro and pathing", sections["act_1_macro"]))
    advice_rows.extend(paragraph_rows("star_economy", "chapters/05_star_economy.md", "Star economy", sections["star_economy"]))
    advice_rows.extend(enemy_rows)
    advice_rows.extend(micro_rows)
    advice_rows.extend(faq_rows)

    chapter_columns = ["chapter_id", "title", "source_heading", "file", "topics"]
    neow_columns = ["name", "category", "listed_with_category", "entities", "tags", "notes"]
    card_columns = [
        "name",
        "tier",
        "tier_folder",
        "rarity",
        "type",
        "energy_cost",
        "star_cost",
        "pick_bucket",
        "block_role",
        "aoe_role",
        "boss_damage_role",
        "speculative_pick",
        "entities",
        "tags",
        "guide_evaluation",
        "file",
    ]
    advice_columns = ["id", "chapter", "subsection", "kind", "title", "tags", "entities", "text", "source_file"]

    write_tsv(kb_dir / "chapter_index.tsv", chapter_rows, chapter_columns)
    write_tsv(kb_dir / "neow_bonus.tsv", neow_rows, neow_columns)
    write_tsv(kb_dir / "card_pick_metadata.tsv", card_rows, card_columns)
    write_tsv(kb_dir / "advice_index.tsv", advice_rows, advice_columns)

    query_index = {
        "metadata": {
            "guide_name": kb_dir.name,
            "source_text_file": source_path.name,
            "generated_on": date.today().isoformat(),
            "chapter_count": len(chapter_rows),
            "neow_bonus_count": len(neow_rows),
            "card_pick_count": len(card_rows),
            "advice_count": len(advice_rows),
        },
        "chapters": chapter_rows,
        "neow_bonus": neow_rows,
        "card_pick_metadata": card_rows,
        "advice_index": advice_rows,
    }
    write_text(kb_dir / "guide_query_index.json", json.dumps(query_index, indent=2))
    write_text(
        kb_dir / "README.md",
        build_readme(kb_dir.name, source_path.name, base_index, chapter_rows, neow_rows, card_rows, advice_rows),
    )


if __name__ == "__main__":
    main()
