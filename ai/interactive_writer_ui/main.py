"""
main.py
Local GUI for AI-assisted academic writing using Streamlit.

Features:
- Generate paragraphs from topic prompts
- Rephrase and beautify input text
- Live preview + save to drafts
- Learns your style (reinforcement updates)
- ReviewerAgent toggle for academic feedback

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

import streamlit as st
import os
from datetime import datetime

from writer_core.auto_drafter import draft_paragraph
from writer_core.sentence_rephraser import rephrase
from writer_core.grammar_beautifier import beautify
from writer_core.formatting_engine import format_paragraph
from writer_core.user_style_rl_agent import update_feedback, get_current_style

from academic_tools.mode_controller import enable_reviewer, disable_reviewer, is_reviewer_enabled
from academic_tools.reviewer_agent import review_paragraph

# Set up UI
st.set_page_config(page_title="📝 Thesis AI Writer", layout="centered")

DRAFTS_DIR = "documents/thesis_drafts/"
os.makedirs(DRAFTS_DIR, exist_ok=True)

st.title("📝 Thesis AI Writing Assistant")
st.markdown("Boost your writing with AI — generate, polish, and perfect academic content.")

# Sidebar settings
st.sidebar.title("Settings")
tone = st.sidebar.selectbox("Tone", ["formal", "informal"])
length = st.sidebar.selectbox("Paragraph Length", ["short", "medium", "long"])
task = st.sidebar.radio("Task Mode", ["🧠 Draft New", "🔁 Rephrase", "✨ Beautify", "🧪 Review"])
section = st.sidebar.text_input("Section Tag", "intro")
give_feedback = st.sidebar.checkbox("Provide Feedback")
reviewer_toggle = st.sidebar.checkbox("Enable Reviewer Agent")

# Toggle reviewer agent
if reviewer_toggle:
    enable_reviewer()
else:
    disable_reviewer()

# Main Interface Logic
result = None

if task == "🧠 Draft New":
    topic = st.text_input("Enter a topic or thesis point:")
    if st.button("Generate Paragraph"):
        if not topic:
            st.warning("Please enter a topic.")
        else:
            style = get_current_style()
            result = draft_paragraph(topic=topic, tone=tone or style['tone'], length=length or style['length'])
            st.text_area("📄 Drafted Paragraph:", result, height=250)

elif task == "🔁 Rephrase":
    text_input = st.text_area("Enter text to rephrase:")
    if st.button("Rephrase"):
        if not text_input:
            st.warning("Please enter some text.")
        else:
            result = rephrase(text_input)
            st.text_area("🌀 Rephrased Output:", result, height=250)

elif task == "✨ Beautify":
    text_input = st.text_area("Enter text to beautify:")
    if st.button("Beautify"):
        if not text_input:
            st.warning("Please enter text.")
        else:
            result = beautify(text_input)
            st.text_area("🌟 Beautified Output:", result, height=250)

elif task == "🧪 Review":
    text_input = st.text_area("Paste your paragraph to review:")
    if st.button("Review"):
        if not text_input:
            st.warning("Please paste text for review.")
        else:
            result = review_paragraph(text_input)
            st.text_area("🧠 Reviewer Feedback:", result, height=250)

# Save + Feedback
if result:
    if st.button("💾 Save to Drafts"):
        filename = os.path.join(DRAFTS_DIR, f"{section}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
        with open(filename, "w") as f:
            f.write(result)
        st.success(f"Saved to {filename}")

    if give_feedback:
        score = st.slider("Rate this output (0=Bad, 10=Great)", 0, 10, 7)
        update_feedback(formality=tone, score=score)
        st.info("✅ Feedback saved! The AI will adapt to your style.")
