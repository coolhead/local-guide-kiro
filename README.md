# The Local Guide — Bengaluru (Kiro Heroes Week 5)

A simple local guide agent that understands Bengaluru (Bangalore) nuances like slang, areas, street food habits, and traffic heuristics using a **custom context file**.

## Key Idea
Instead of hardcoding local knowledge in code, this project encodes it in:
- **`.kiro/product.md`** (custom context)

The agent reads this context to answer in a locally grounded way.


## How it works

![Architecture](docs/architecture.png)

1. User question
2. Context selected from `.kiro/product.md`
3. Prompt constructed with strict output rules
4. Amazon Bedrock (Titan Text Lite)
5. Deterministic, grounded response

## CLI Demo

![CLI Demo](docs/agent-cli-demo.png)

Example output:
```text
- VV Puram (Food Street): classic South Indian street food; evenings are best.
- Jayanagar: traditional spots + snacks; family-friendly.
- Church Street / MG Road: quick bites + cafes; walkable hangout zone.
Traffic tip: Expect delays — leave early or try after 9 PM.
```

## Repo Structure
- `.kiro/product.md` — Bengaluru local knowledge and behavior rules
- `agent.py` — CLI demo (prints multiple prompts)
- `app.py` — Optional Streamlit UI demo

## Run (CLI)
```bash
python agent.py
```
### Run (Streamlit UI - optional)
```
pip install -r requirements.txt
streamlit run app.py
```
## Example Prompts

Boss, I'm near Silk Board at 6 PM. Suggest food and how to avoid traffic pain.

Translate: "Adjust maadi" and "Scene illa" in plain English.

I'm in Indiranagar on a Saturday night. Street food recommendations?

I have 2 hours free near MG Road. What should I do that's walkable and chill?


