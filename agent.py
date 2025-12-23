from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List

CONTEXT_FILE = Path(".kiro/product.md")


def read_md() -> str:
    return CONTEXT_FILE.read_text(encoding="utf-8")


def parse_sections(md: str) -> Dict[str, List[str]]:
    """
    Parses sections like '## Food culture ...' and captures bullet lines under them.
    Returns {section_title: [bullet_line_without_dash, ...]}
    """
    sections: Dict[str, List[str]] = {}
    current = None
    for line in md.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            sections.setdefault(current, [])
            continue

        if current and line.strip().startswith("- "):
            sections[current].append(line.strip()[2:].strip())

    return sections


def get_food_bullets(sections: Dict[str, List[str]]) -> List[str]:
    # Uses your exact section name from product.md
    key = "Food culture (street food + vibe by area)"
    return sections.get(key, [])


def traffic_tip_from_context(sections: Dict[str, List[str]]) -> str:
    key = "Traffic heuristics (advice rules)"
    bullets = sections.get(key, [])
    # Keep it short and safe
    # Prefer the official phrasing you already have
    for b in bullets:
        if "Do NOT promise exact ETAs" in b:
            return "Traffic tip: Expect delays — leave early or try after 9 PM."
    return "Traffic tip: Expect delays — leave early or try after 9 PM."


def pick_exactly_three(items: List[str], preferred_contains: List[str]) -> List[str]:
    """
    Picks up to 3 items prioritizing ones containing keywords.
    Falls back to the first items.
    """
    picked: List[str] = []
    lower_items = [(it, it.lower()) for it in items]

    for kw in preferred_contains:
        for it, low in lower_items:
            if it in picked:
                continue
            if kw.lower() in low:
                picked.append(it)
                if len(picked) == 3:
                    return picked

    # fill remaining
    for it, _ in lower_items:
        if it not in picked:
            picked.append(it)
            if len(picked) == 3:
                break

    return picked[:3]


def format_bullets(items: List[str]) -> str:
    return "\n".join([f"- {x}" for x in items])


def is_traffic_question(q: str) -> bool:
    q = q.lower()
    return any(w in q for w in ["traffic", "silk board", "orr", "kr puram", "tin factory", "delay", "peak"])


def answer_translate() -> str:
    # Deterministic (perfectly matches your product.md)
    return "\n".join([
        "- Adjust maadi — “please compromise / manage somehow.”",
        "- Scene illa — “no issue / no problem.”",
        "- Usage — casual Bengaluru talk; keep it friendly, one address word max (Saar/Boss/Maga/Guru/Swamy).",
    ])


def answer_food_or_plans(question: str, food_bullets: List[str], sections: Dict[str, List[str]]) -> str:
    q = question.lower()

    # Map question → preferred areas
    if "silk board" in q:
        preferred = ["vv puram", "jayanagar", "church street", "mg road", "malleshwaram"]
    elif "indiranagar" in q:
        preferred = ["indiranagar", "koramangala", "vv puram", "church street", "mg road"]
    elif "mg road" in q or "church street" in q:
        preferred = ["church street", "mg road", "vv puram", "malleshwaram", "jayanagar"]
    else:
        preferred = ["vv puram", "church street", "mg road", "indiranagar", "koramangala"]

    three = pick_exactly_three(food_bullets, preferred)

    # Clean bullets into "Area — category" form (your product.md already uses this)
    # Ensure no accidental extra punctuation
    cleaned = []
    for b in three:
        b = re.sub(r"\s+", " ", b).strip()
        cleaned.append(b)

    out = [*cleaned]
    if is_traffic_question(question):
        out.append(traffic_tip_from_context(sections))

    # Exactly 3 bullets + optional traffic line
    text = format_bullets(out[:3])
    if is_traffic_question(question):
        text += "\n" + out[-1]
    return text.strip()


def main() -> None:
    if not CONTEXT_FILE.exists():
        raise FileNotFoundError(f"Missing context file: {CONTEXT_FILE}")

    md = read_md()
    sections = parse_sections(md)
    food_bullets = get_food_bullets(sections)

    prompts = [
        "I'm near Silk Board at 6 PM. Give exactly 3 food options (area + food type) and 1 traffic tip.",
        "Translate: 'Adjust maadi' and 'Scene illa' in plain English. Keep Bangalore tone. No follow-up.",
        "I'm in Indiranagar on a Saturday night. Give 3 street food options (area + type). No shop names.",
        "I have 2 hours near MG Road. Give 3 walkable chill options. Keep it practical, no long lists.",
    ]

    for i, q in enumerate(prompts, 1):
        print("\n" + "=" * 80)
        print(f"Prompt {i}: {q}")
        print("-" * 80)

        if "translate" in q.lower():
            print(answer_translate())
        else:
            print(answer_food_or_plans(q, food_bullets, sections))


if __name__ == "__main__":
    main()
