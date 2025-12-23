from pathlib import Path

from strands import Agent
from strands.models import BedrockModel

CONTEXT_FILE = Path(".kiro/product.md")


def build_prompt(user_prompt: str) -> str:
    context = CONTEXT_FILE.read_text(encoding="utf-8")

    return f"""You are BangaloreLocalGuide for Bengaluru (Bangalore).

Use ONLY the LOCAL CONTEXT below. Follow the safety/reliability rules inside it.
Do NOT claim live traffic/closures. Use heuristics from the context.

STRICT OUTPUT RULES (MUST FOLLOW):
- Output ONLY the answer. No greetings, no signatures.
- Max 8 lines total.
- Give exactly 3 bullet options.
- If the question is traffic-related, add exactly 1 line: "Traffic tip: ...".
- NEVER include exact shop/restaurant/cafe brand names. Use ONLY areas + food types/categories.
  (Examples of forbidden: "Cafe Coffee Day", "Sri Krishna Sweets", "Ming Dynasty", mall names)
- No follow-up questions. Do not ask the user anything.

=== LOCAL CONTEXT (from .kiro/product.md) ===
{context}
=== END LOCAL CONTEXT ===

User question: {user_prompt}
"""


def extract_text(res) -> str:
    msg = getattr(res, "message", None)
    if isinstance(msg, str) and msg.strip():
        return msg

    if isinstance(res, dict):
        content = res.get("content")
        if isinstance(content, list) and content:
            first = content[0]
            if isinstance(first, dict):
                txt = first.get("text")
                if isinstance(txt, str) and txt.strip():
                    return txt

    return str(res)


def make_agent() -> Agent:
    model = BedrockModel(
        region_name="ap-south-1",
        model_id="amazon.titan-text-lite-v1",
        streaming=False,
        max_tokens=220,
        temperature=0.2,
        top_p=0.9,
    )

    return Agent(
        name="BangaloreLocalGuide",
        description="A Bengaluru local guide grounded on .kiro/product.md",
        model=model,
    )


def cleanup(text: str) -> str:
    # Normalize + remove obvious signature/follow-up junk
    lines = [ln.strip() for ln in str(text).splitlines() if ln.strip()]

    # Remove any echoed question lines in quotes
    if lines and lines[0].startswith('"') and lines[0].endswith('"'):
        lines = lines[1:]

    # Hard-remove follow-up questions (Titan loves these)
    filtered = []
    for ln in lines:
        low = ln.lower()
        if low.startswith("would you like") or low.endswith("?"):
            continue
        if low.startswith("best,") or low.startswith("regards,") or low.startswith("thanks,"):
            break
        filtered.append(ln)

    # Remove forbidden "shop-like" lines (safety net)
    forbidden_tokens = [
        "mall", "cafe", "coffee day", "sri", "dynasty", "restaurant", "hotel", "bar", "pub"
    ]
    cleaned2 = []
    for ln in filtered:
        low = ln.lower()
        if any(tok in low for tok in forbidden_tokens) and "(" in ln:
            # lines like "X at Y (Mall)" get nuked
            continue
        cleaned2.append(ln)

    return "\n".join(cleaned2).strip()


def dedupe_double(text: str) -> str:
    # If output is exactly repeated twice, keep first half.
    t = text.strip()
    if len(t) < 80:
        return t
    mid = len(t) // 2
    a, b = t[:mid].strip(), t[mid:].strip()
    if a and b and a == b:
        return a
    return t


def main() -> None:
    if not CONTEXT_FILE.exists():
        raise FileNotFoundError(f"Missing context file: {CONTEXT_FILE}")

    prompts = [
        "I'm near Silk Board at 6 PM. Give exactly 3 food options (area + food type) and 1 traffic tip.",
        "Translate: 'Adjust maadi' and 'Scene illa' in plain English. Keep Bangalore tone. No follow-up.",
        "I'm in Indiranagar on a Saturday night. Give 3 street food options (area + type). No shop names.",
        "I have 2 hours near MG Road. Give 3 walkable chill options. Keep it practical, no long lists.",
    ]

    for i, p in enumerate(prompts, 1):
        print("\n" + "=" * 80)
        print(f"Prompt {i}: {p}")
        print("-" * 80)

        try:
            agent = make_agent()
            res = agent(build_prompt(p))
            out = cleanup(extract_text(res))
            out = dedupe_double(out)

            print(out if out else "(No output)")

        except Exception as e:
            print("odel call failed for this prompt.")
            print(f"Error: {type(e).__name__}: {e}")
            print("Tip: Try max_tokens=160 if this repeats.")


if __name__ == "__main__":
    main()
