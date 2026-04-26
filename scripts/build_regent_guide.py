from __future__ import annotations

import csv
import json
import re
from pathlib import Path


GUIDE_NAME = "regent_guide_xecnar_0.103.2"
SOURCE_IMAGE = "xecnar-guide.png"
HEADER_TEXT = 'Regent cards 0.103.2 - unordered within "tiers"'

TIERS = [
    {
        "name": '"The cards" - Completely overstatted',
        "folder": "01_the_cards_completely_overstatted",
        "cards": [
            {
                "name": "Astral Pulse",
                "rarity": "common",
                "type": "Attack",
                "energy_cost": 0,
                "star_cost": 3,
                "description": "Deal 14 damage to ALL enemies.",
            },
            {
                "name": "Big Bang",
                "rarity": "rare",
                "type": "Skill",
                "energy_cost": 0,
                "star_cost": None,
                "description": "Draw 1 card. Gain 1 energy. Gain 1 vigor. Forge 5. Exhaust.",
            },
            {
                "name": "Reflect",
                "rarity": "uncommon",
                "type": "Skill",
                "energy_cost": 1,
                "star_cost": 3,
                "description": "Gain 17 Block. Blocked attack damage is reflected to your attacker this turn.",
            },
            {
                "name": "Bulwark",
                "rarity": "uncommon",
                "type": "Skill",
                "energy_cost": 2,
                "star_cost": None,
                "description": "Gain 13 Block. Forge 10.",
            },
            {
                "name": "Crash Landing",
                "rarity": "rare",
                "type": "Attack",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Deal 21 damage to ALL enemies. Fill your Hand with Debris.",
            },
            {
                "name": "GUARDS!!!",
                "rarity": "rare",
                "type": "Skill",
                "energy_cost": 2,
                "star_cost": None,
                "description": "Transform any number of cards in your Hand into Minion Sacrifice. Exhaust.",
            },
            {
                "name": "Meteor Shower",
                "rarity": "ancient",
                "type": "Attack",
                "energy_cost": 0,
                "star_cost": 2,
                "description": "Deal 14 damage to ALL enemies. Apply 2 Weak and 2 Vulnerable to ALL enemies.",
            },
        ],
    },
    {
        "name": "Broken block engine",
        "folder": "02_broken_block_engine",
        "cards": [
            {
                "name": "Child of the Stars",
                "rarity": "uncommon",
                "type": "Power",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Whenever you spend stars, gain 2 Block for each star spent.",
            },
            {
                "name": "Pillar of Creation",
                "rarity": "uncommon",
                "type": "Power",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Whenever you create a card, gain 3 Block.",
            },
        ],
    },
    {
        "name": "Very strong powers - worth picking even early",
        "folder": "03_very_strong_powers_worth_picking_even_early",
        "cards": [
            {
                "name": "Spectrum Shift",
                "rarity": "uncommon",
                "type": "Power",
                "energy_cost": 2,
                "star_cost": None,
                "description": "At the start of your turn, add 1 random Colorless card into your Hand.",
            },
            {
                "name": "Void Form",
                "rarity": "rare",
                "type": "Power",
                "energy_cost": 3,
                "star_cost": None,
                "description": "End your turn. The first 2 cards you play each turn are free to play.",
            },
            {
                "name": "Tyranny",
                "rarity": "rare",
                "type": "Power",
                "energy_cost": 1,
                "star_cost": None,
                "description": "At the start of your turn, draw 1 card and Exhaust 1 card from your Hand.",
            },
        ],
    },
    {
        "name": "Generally good (Gamble is only good upgraded)",
        "folder": "04_generally_good",
        "cards": [
            {
                "name": "Convergence",
                "rarity": "uncommon",
                "type": "Skill",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Next turn, gain 1 energy and 1 star. Retain your Hand this turn.",
            },
            {
                "name": "CHARGE!!",
                "rarity": "uncommon",
                "type": "Skill",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Choose 2 cards in your Draw Pile to Transform into Minion Strikes.",
            },
            {
                "name": "Bundle of Joy",
                "rarity": "rare",
                "type": "Skill",
                "energy_cost": 2,
                "star_cost": None,
                "description": "Add 3 random Colorless cards into your Hand. Exhaust.",
            },
            {
                "name": "Dying Star",
                "rarity": "uncommon",
                "type": "Attack",
                "energy_cost": 1,
                "star_cost": 3,
                "description": "Ethereal. Deal 9 damage to ALL enemies. ALL enemies lose 9 Strength this turn.",
            },
            {
                "name": "Gamma Blast",
                "rarity": "uncommon",
                "type": "Attack",
                "energy_cost": 0,
                "star_cost": 3,
                "description": "Deal 13 damage. Apply 2 Weak. Apply 2 Vulnerable.",
            },
            {
                "name": "Gather Light",
                "rarity": "common",
                "type": "Skill",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Gain 7 Block. Gain 1 star.",
            },
            {
                "name": "Glow",
                "rarity": "common",
                "type": "Skill",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Gain 1 star. Draw 2 cards.",
            },
            {
                "name": "Know Thy Place",
                "rarity": "common",
                "type": "Skill",
                "energy_cost": 0,
                "star_cost": None,
                "description": "Apply 1 Weak. Apply 1 Vulnerable. Exhaust.",
            },
            {
                "name": "Particle Wall",
                "rarity": "uncommon",
                "type": "Skill",
                "energy_cost": 0,
                "star_cost": 2,
                "description": "Gain 9 Block. Return this card to your Hand.",
            },
            {
                "name": "Quasar",
                "rarity": "uncommon",
                "type": "Skill",
                "energy_cost": 0,
                "star_cost": 2,
                "description": "Choose 1 of 3 random Colorless cards to add into your Hand.",
            },
            {
                "name": "Radiate",
                "rarity": "uncommon",
                "type": "Attack",
                "energy_cost": 0,
                "star_cost": None,
                "description": "Deal 3 damage to ALL enemies for each star gained this turn.",
            },
            {
                "name": "Bombardment",
                "rarity": "rare",
                "type": "Attack",
                "energy_cost": 3,
                "star_cost": None,
                "description": "Deal 18 damage. At the start of your turn, play this from the Exhaust Pile. Exhaust.",
            },
            {
                "name": "The Sealed Throne",
                "rarity": "ancient",
                "type": "Power",
                "energy_cost": 1,
                "star_cost": 3,
                "description": "Whenever you play a card, gain 1 star.",
            },
            {
                "name": "Royal Gamble",
                "rarity": "uncommon",
                "type": "Skill",
                "energy_cost": 0,
                "star_cost": 5,
                "description": "Gain 9 stars. Exhaust.",
            },
        ],
    },
    {
        "name": "Good early game - pick 1 or 2 if there's no overstatted cards yet",
        "folder": "05_good_early_game",
        "cards": [
            {
                "name": "Collision Course",
                "rarity": "common",
                "type": "Attack",
                "energy_cost": 0,
                "star_cost": None,
                "description": "Deal 9 damage. Add a Debris into your Hand.",
            },
            {
                "name": "Cloak of Stars",
                "rarity": "common",
                "type": "Skill",
                "energy_cost": 0,
                "star_cost": 1,
                "description": "Gain 7 Block.",
            },
            {
                "name": "Refine Blade",
                "rarity": "common",
                "type": "Skill",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Forge 6. Next turn, gain 1 energy.",
            },
            {
                "name": "Wrought in War",
                "rarity": "common",
                "type": "Attack",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Deal 7 damage. Forge 5.",
            },
        ],
    },
    {
        "name": "Strong powers but a bit harder to carry early",
        "folder": "06_strong_powers_but_harder_to_carry_early",
        "cards": [
            {
                "name": "Orbit",
                "rarity": "uncommon",
                "type": "Power",
                "energy_cost": 2,
                "star_cost": None,
                "description": "Every 4 energy you spend, gain 1 vigor.",
            },
            {
                "name": "Royalties",
                "rarity": "rare",
                "type": "Power",
                "energy_cost": 1,
                "star_cost": None,
                "description": "At the end of combat, gain 30 Gold.",
            },
        ],
    },
    {
        "name": "Mediocre - preferably skip but you have to add something to the base deck at some point",
        "folder": "07_mediocre",
        "cards": [
            {
                "name": "Celestial Might",
                "rarity": "common",
                "type": "Attack",
                "energy_cost": 2,
                "star_cost": None,
                "description": "Deal 6 damage 3 times.",
            },
            {
                "name": "Crescent Spear",
                "rarity": "common",
                "type": "Attack",
                "energy_cost": 1,
                "star_cost": 1,
                "description": "Deal 6 damage. Deals 2 additional damage for ALL your cards that have a star cost.",
            },
            {
                "name": "Cosmic Indifference",
                "rarity": "uncommon",
                "type": "Skill",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Gain 6 Block. Put a card from your Discard Pile on top of your Draw Pile.",
            },
            {
                "name": "Glitterstream",
                "rarity": "common",
                "type": "Skill",
                "energy_cost": 2,
                "star_cost": None,
                "description": "Gain 11 Block. Next turn, gain 4 Block.",
            },
            {
                "name": "Hegemony",
                "rarity": "uncommon",
                "type": "Attack",
                "energy_cost": 2,
                "star_cost": None,
                "description": "Deal 15 damage. Next turn, gain 2 energy.",
            },
            {
                "name": "Manifest Authority",
                "rarity": "uncommon",
                "type": "Skill",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Gain 7 Block. Add 1 random Colorless card into your Hand.",
            },
            {
                "name": "Patter",
                "rarity": "common",
                "type": "Skill",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Gain 8 Block. Gain 2 Vigor.",
            },
            {
                "name": "Crush Under",
                "rarity": "common",
                "type": "Attack",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Deal 7 damage to ALL enemies. ALL enemies lose 1 Strength this turn.",
            },
            {
                "name": "Knockout Blow",
                "rarity": "uncommon",
                "type": "Attack",
                "energy_cost": 3,
                "star_cost": None,
                "description": "Deal 30 damage. If this kills an enemy, gain 5 stars.",
            },
        ],
    },
    {
        "name": "Good boss damage",
        "folder": "08_good_boss_damage",
        "cards": [
            {
                "name": "Arsenal",
                "rarity": "rare",
                "type": "Power",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Whenever you play a Colorless card, gain 1 Strength.",
            },
            {
                "name": "Kingly Kick",
                "rarity": "uncommon",
                "type": "Attack",
                "energy_cost": 4,
                "star_cost": None,
                "description": "Deal 24 damage. Whenever you draw this card, reduce its cost by 1.",
            },
            {
                "name": "Supermassive",
                "rarity": "uncommon",
                "type": "Attack",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Deal 5 damage. Deals 3 additional damage for each card you created this combat.",
            },
        ],
    },
    {
        "name": "Desperate boss damage",
        "folder": "09_desperate_boss_damage",
        "cards": [
            {
                "name": "Beat into Shape",
                "rarity": "rare",
                "type": "Attack",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Deal 5 damage. Forge 5. Forges an additional 5 for every other time you have hit the enemy this turn.",
            },
            {
                "name": "Devastate",
                "rarity": "uncommon",
                "type": "Attack",
                "energy_cost": 1,
                "star_cost": 4,
                "description": "Deal 30 damage.",
            },
            {
                "name": "Kingly Punch",
                "rarity": "uncommon",
                "type": "Attack",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Deal 8 damage. Whenever you draw this card, increase its damage by 3 this combat.",
            },
            {
                "name": "Furnace",
                "rarity": "uncommon",
                "type": "Power",
                "energy_cost": 1,
                "star_cost": None,
                "description": "At the start of your turn, Forge 4.",
            },
            {
                "name": "Sword Sage",
                "rarity": "rare",
                "type": "Power",
                "energy_cost": 2,
                "star_cost": None,
                "description": "Increase the cost of Sovereign Blade by 1. Sovereign Blade now hits an additional time.",
            },
            {
                "name": "The Smith",
                "rarity": "rare",
                "type": "Skill",
                "energy_cost": 1,
                "star_cost": 4,
                "description": "Forge 30.",
            },
        ],
    },
    {
        "name": "Some niche uses",
        "folder": "10_some_niche_uses",
        "cards": [
            {
                "name": "Black Hole",
                "rarity": "uncommon",
                "type": "Power",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Whenever you spend or gain a star, deal 3 damage to ALL enemies.",
            },
            {
                "name": "Heirloom Hammer",
                "rarity": "rare",
                "type": "Attack",
                "energy_cost": 2,
                "star_cost": None,
                "description": "Deal 17 damage. Choose a Colorless card in your Hand. Add a copy of that card into your Hand.",
            },
            {
                "name": "Seeking Edge",
                "rarity": "rare",
                "type": "Power",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Forge 7. Sovereign Blade now deals damage to ALL enemies.",
            },
            {
                "name": "Comet",
                "rarity": "rare",
                "type": "Attack",
                "energy_cost": 0,
                "star_cost": 5,
                "description": "Deal 33 damage. Apply 3 Weak. Apply 3 Vulnerable.",
            },
            {
                "name": "Foregone Conclusion",
                "rarity": "uncommon",
                "type": "Skill",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Next turn, put 2 cards from your Draw Pile into your Hand.",
            },
            {
                "name": "Glimmer",
                "rarity": "uncommon",
                "type": "Skill",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Draw 3 cards. Put 1 card from your Hand on top of your Draw Pile.",
            },
            {
                "name": "Heavenly Drill",
                "rarity": "rare",
                "type": "Attack",
                "energy_cost": "X",
                "star_cost": None,
                "description": "Deal 8 damage X times. Double X if it is 4 or more.",
            },
            {
                "name": "Lunar Blast",
                "rarity": "uncommon",
                "type": "Attack",
                "energy_cost": 0,
                "star_cost": None,
                "description": "Deal 4 damage for each Skill already played this turn.",
            },
            {
                "name": "Make It So",
                "rarity": "rare",
                "type": "Attack",
                "energy_cost": 0,
                "star_cost": None,
                "description": "Deal 6 damage. Every 3 Skills you play in a turn, put this into your Hand.",
            },
            {
                "name": "Pale Blue Dot",
                "rarity": "uncommon",
                "type": "Power",
                "energy_cost": 1,
                "star_cost": None,
                "description": "If you play 5 or more cards in a turn, draw 1 card at the start of your next turn.",
            },
            {
                "name": "Parry",
                "rarity": "uncommon",
                "type": "Power",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Whenever you play Sovereign Blade, gain 6 Block.",
            },
            {
                "name": "Hidden Cache",
                "rarity": "common",
                "type": "Skill",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Gain 1 star. Next turn, gain 3 stars.",
            },
            {
                "name": "Genesis",
                "rarity": "rare",
                "type": "Power",
                "energy_cost": 2,
                "star_cost": None,
                "description": "At the start of your turn, gain 2 stars.",
            },
            {
                "name": "Alignment",
                "rarity": "uncommon",
                "type": "Skill",
                "energy_cost": 0,
                "star_cost": 2,
                "description": "Gain 2 energy.",
            },
            {
                "name": "BEGONE!",
                "rarity": "common",
                "type": "Attack",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Deal 4 damage. Choose a card in your Hand to Transform into Minion Dive Bomb.",
            },
            {
                "name": "Stardust",
                "rarity": "uncommon",
                "type": "Attack",
                "energy_cost": 0,
                "star_cost": "X",
                "description": "Deal 5 damage to a random enemy X times.",
            },
            {
                "name": "Summon Forth",
                "rarity": "uncommon",
                "type": "Skill",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Forge 8. Put Sovereign Blade into your Hand from anywhere.",
            },
            {
                "name": "Decisions, Decisions",
                "rarity": "rare",
                "type": "Skill",
                "energy_cost": 0,
                "star_cost": 6,
                "description": "Draw 3 cards. Choose a Skill in your Hand and play it 3 times. Exhaust.",
            },
        ],
    },
    {
        "name": "Skip in most cases",
        "folder": "11_skip_in_most_cases",
        "cards": [
            {
                "name": "Conqueror",
                "rarity": "uncommon",
                "type": "Skill",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Forge 3. Sovereign Blade deals double damage to the enemy this turn.",
            },
            {
                "name": "Neutron Aegis",
                "rarity": "rare",
                "type": "Power",
                "energy_cost": 1,
                "star_cost": 5,
                "description": "Gain 8 Plating.",
            },
            {
                "name": "Monarch's Gaze",
                "rarity": "rare",
                "type": "Power",
                "energy_cost": 3,
                "star_cost": None,
                "description": "Whenever you attack an enemy, it loses 1 Strength this turn.",
            },
            {
                "name": "Terraforming",
                "rarity": "uncommon",
                "type": "Skill",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Gain 6 Vigor.",
            },
            {
                "name": "Shining Strike",
                "rarity": "uncommon",
                "type": "Attack",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Deal 8 damage. Gain 1 star. Put this card on top of your Draw Pile.",
            },
            {
                "name": "Solar Strike",
                "rarity": "common",
                "type": "Attack",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Deal 8 damage. Gain 1 star.",
            },
            {
                "name": "Resonance",
                "rarity": "uncommon",
                "type": "Skill",
                "energy_cost": 1,
                "star_cost": 3,
                "description": "Gain 1 Strength. ALL enemies lose 1 Strength.",
            },
            {
                "name": "Prophesize",
                "rarity": "uncommon",
                "type": "Skill",
                "energy_cost": 2,
                "star_cost": None,
                "description": "Draw 6 cards.",
            },
            {
                "name": "Guiding Star",
                "rarity": "common",
                "type": "Attack",
                "energy_cost": 1,
                "star_cost": 2,
                "description": "Deal 12 damage. Next turn, draw 2 cards.",
            },
            {
                "name": "I Am Invincible",
                "rarity": "rare",
                "type": "Skill",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Gain 9 Block. At the end of your turn, if this is on top of your Draw Pile, play it.",
            },
            {
                "name": "Monologue",
                "rarity": "uncommon",
                "type": "Skill",
                "energy_cost": 0,
                "star_cost": None,
                "description": "Whenever you play a card this turn, gain 1 Strength this turn.",
            },
            {
                "name": "Photon Cut",
                "rarity": "common",
                "type": "Attack",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Deal 10 damage. Draw 1 card. Put 1 card from your Hand on top of your Draw Pile.",
            },
            {
                "name": "Spoils of Battle",
                "rarity": "common",
                "type": "Skill",
                "energy_cost": 1,
                "star_cost": None,
                "description": "Forge 10.",
            },
            {
                "name": "Seven Stars",
                "rarity": "rare",
                "type": "Attack",
                "energy_cost": 2,
                "star_cost": 7,
                "description": "Deal 7 damage to ALL enemies 7 times.",
            },
        ],
    },
]


def slugify(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return text.strip("_")


def infer_tags(tier_name: str, card: dict) -> list[str]:
    description = card["description"].lower()
    tags = {card["type"].lower(), card["rarity"]}

    if "block" in description:
        tags.add("block")
    if "all enemies" in description:
        tags.add("aoe")
    if "draw" in description:
        tags.add("draw")
    if "colorless" in description:
        tags.add("colorless")
    if "forge" in description:
        tags.add("forge")
    if "strength" in description:
        tags.add("strength")
    if "weak" in description or "vulnerable" in description:
        tags.add("debuff")
    if "sov" in description or "sovereign blade" in description:
        tags.add("sovereign_blade")
    if "transform" in description:
        tags.add("transform")
    if "create" in description or "add " in description:
        tags.add("card_generation")
    if "retain your hand" in description:
        tags.add("retain")
    if "gain 1 star" in description or "gain 2 stars" in description or "gain 3 stars" in description or "gain 9 stars" in description:
        tags.add("star_gain")
    if "boss damage" in tier_name.lower():
        tags.add("boss_damage")
    if "block engine" in tier_name.lower():
        tags.add("block_engine")
    if "good early game" in tier_name.lower():
        tags.add("early_game")

    return sorted(tags)


def write_text(path: Path, text: str) -> None:
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def render_card_markdown(card: dict) -> str:
    star_cost = card["star_cost"] if card["star_cost"] is not None else "None"
    lines = [
        f"# {card['name']}",
        "",
        f"- Tier: {card['tier']}",
        f"- Rarity: {card['rarity']}",
        f"- Type: {card['type']}",
        f"- Energy cost: {card['energy_cost']}",
        f"- Star cost: {star_cost}",
        f"- Tags: {', '.join(card['tags'])}",
        f"- Source image: {SOURCE_IMAGE}",
        "",
        "## Description",
        "",
        card["description"],
        "",
        "## Notes",
        "",
        "Card text was transcribed from the supplied tier-list image. Icon-only resources were expanded into plain English terms such as energy, star, vigor, Strength, Weak, and Vulnerable.",
    ]
    return "\n".join(lines)


def main() -> None:
    output_dir = Path(GUIDE_NAME)
    output_dir.mkdir(exist_ok=True)

    cards: list[dict] = []
    tiers_summary: list[dict] = []
    extracted_lines = [HEADER_TEXT, ""]

    for tier in TIERS:
        tier_dir = output_dir / tier["folder"]
        tier_dir.mkdir(exist_ok=True)

        tier_cards = []
        extracted_lines.append(f"## {tier['name']}")
        extracted_lines.append("")

        for card in tier["cards"]:
            card_record = dict(card)
            card_record["tier"] = tier["name"]
            card_record["tier_folder"] = tier["folder"]
            card_record["tags"] = infer_tags(tier["name"], card_record)
            card_record["slug"] = slugify(card_record["name"])
            card_record["file"] = f"{tier['folder']}/{card_record['slug']}.md"
            cards.append(card_record)
            tier_cards.append(card_record)

            extracted_lines.append(
                f"- {card_record['name']} [{card_record['rarity']} {card_record['type']}] "
                f"(energy={card_record['energy_cost']}, star={card_record['star_cost'] if card_record['star_cost'] is not None else 'None'}): "
                f"{card_record['description']}"
            )

            write_text(tier_dir / f"{card_record['slug']}.md", render_card_markdown(card_record))

        extracted_lines.append("")

        tier_readme_lines = [
            f"# {tier['name']}",
            "",
            f"- Folder: `{tier['folder']}`",
            f"- Cards: {len(tier_cards)}",
            "",
            "## Card Files",
            "",
        ]
        for card_record in tier_cards:
            tier_readme_lines.append(f"- `{card_record['slug']}.md`: {card_record['name']}")
        write_text(tier_dir / "README.md", "\n".join(tier_readme_lines))

        tiers_summary.append(
            {
                "name": tier["name"],
                "folder": tier["folder"],
                "card_count": len(tier_cards),
                "cards": [card["name"] for card in tier_cards],
            }
        )

    cards_by_name = {card["name"]: card for card in cards}

    readme_lines = [
        f"# {GUIDE_NAME}",
        "",
        "- Game: Slay the Spire 2",
        "- Character: Regent",
        "- Version from image: 0.103.2",
        f"- Source image: `{SOURCE_IMAGE}`",
        f"- Total cards indexed: {len(cards)}",
        "- Rarity labels used in the index: common, uncommon, rare, ancient.",
        "",
        "## Files",
        "",
        "- `index.json`: machine-readable index of tiers and cards.",
        "- `card_index.tsv`: flat searchable table of every card.",
        "- `extracted_text.md`: plain-text transcription of the tier list.",
        "- Tier subfolders: one folder per tier, with one markdown file per card.",
        "",
        "## Tier Folders",
        "",
    ]
    for tier in tiers_summary:
        readme_lines.append(f"- `{tier['folder']}`: {tier['name']} ({tier['card_count']} cards)")

    readme_lines.extend(
        [
            "",
            "## Query Hints",
            "",
            "- Search `index.json` by card name to find a card's tier and file.",
            "- Filter `card_index.tsv` by `tier`, `rarity`, or `type` for quick lookups.",
            "- Search descriptions and tags for mechanics such as block, forge, Colorless, or boss damage.",
        ]
    )
    write_text(output_dir / "README.md", "\n".join(readme_lines))

    write_text(output_dir / "extracted_text.md", "\n".join(extracted_lines))

    with (output_dir / "card_index.tsv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t")
        writer.writerow(
            [
                "name",
                "tier",
                "rarity",
                "type",
                "energy_cost",
                "star_cost",
                "tags",
                "file",
                "description",
            ]
        )
        for card in cards:
            writer.writerow(
                [
                    card["name"],
                    card["tier"],
                    card["rarity"],
                    card["type"],
                    card["energy_cost"],
                    "" if card["star_cost"] is None else card["star_cost"],
                    ",".join(card["tags"]),
                    card["file"],
                    card["description"],
                ]
            )

    index = {
        "metadata": {
            "guide_name": GUIDE_NAME,
            "game": "Slay the Spire 2",
            "character": "Regent",
            "version": "0.103.2",
            "source_image": SOURCE_IMAGE,
            "header_text": HEADER_TEXT,
            "card_count": len(cards),
            "tier_count": len(tiers_summary),
        },
        "tiers": tiers_summary,
        "cards": cards,
        "cards_by_name": cards_by_name,
    }
    (output_dir / "index.json").write_text(json.dumps(index, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
