import streamlit as st
from pathlib import Path
from strands import Agent

st.set_page_config(page_title="Bangalore Local Guide", page_icon="🗺️")

CONTEXT_FILE = Path(".kiro/product.md")

st.title("🗺️ The Local Guide — Bengaluru")
st.caption("Kiro-style custom context demo using .kiro/product.md")

if not CONTEXT_FILE.exists():
    st.error("Missing .kiro/product.md")
    st.stop()

agent = Agent(
    name="BangaloreLocalGuide",
    description="A Bengaluru local guide agent grounded on custom context",
    context_files=[str(CONTEXT_FILE)],
)

user_prompt = st.text_input(
    "Ask for local tips (food / slang / traffic / areas):",
    value="Boss, suggest evening street food near Indiranagar and how to avoid peak traffic."
)

if st.button("Ask"):
    res = agent(user_prompt)
    out = getattr(res, "message", None) or str(res)
    st.markdown("### Response")
    st.write(out)

st.markdown("---")
st.markdown("**Context file:** `.kiro/product.md`")
st.code(CONTEXT_FILE.read_text(encoding="utf-8")[:1200] + "\n...\n", language="markdown")
