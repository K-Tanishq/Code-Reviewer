import os
import json
from pathlib import Path
from typing import List
import streamlit as st
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI


# ---------------------- Loading API Key ----------------------
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    st.error("GOOGLE_API_KEY not found. Please add it to a .env file or environment variables.")
    st.stop()


# ---------------------- Prompt Template ----------------------
def _build_prompt() -> ChatPromptTemplate:
    """Prompt template for empathetic code review with fenced code blocks."""
    template = (
        "You are an empathetic senior developer mentoring a teammate.\n"
        "Rewrite the review comments into constructive feedback.\n"
        "For EACH comment, include:\n"
        "1. Positive Rephrasing\n"
        "2. The Why\n"
        "3. Suggested Improvement (always fenced in ```python)\n"
        "4. Resource Link\n\n"
        "At the end, provide a short holistic, encouraging summary.\n\n"
        "Code Snippet:\n"
        "```python\n{code_snippet}\n```\n\n"
        "Original Review Comments:\n- {review_comments}\n"
    )
    return ChatPromptTemplate.from_template(template)


# ---------------------- Report Generator ----------------------
def generate_report(
    code_snippet: str,
    review_comments: List[str],
    model_name: str = "gemini-1.5-flash",  # default = flash
    temperature: float = 0.3,
) -> str:
    """Generate empathetic, educational markdown report."""
    model = ChatGoogleGenerativeAI(model=model_name, temperature=temperature)
    prompt = _build_prompt()
    chain = prompt | model

    response = chain.invoke({
        "code_snippet": code_snippet,
        "review_comments": review_comments,
    })

    return getattr(response, "content", str(response))

#  """This function helps in generating empathetic, educational markdown report from the original review comments."""

# ---------------------- Extract Suggested Code ----------------------
def extract_suggested_code(markdown_report: str) -> str:
    """Extract first suggested improvement code block from Markdown."""
    import re
    matches = re.findall(r"```python(.*?)```", markdown_report, re.DOTALL)
    return matches[0].strip() if matches else ""


# ---------------------- Comparison between original and suggested code ----------------------
def build_markdown_diff(original: str, suggested: str) -> str:
    """Return comparison in Markdown (vertical layout for portability)."""
    if not suggested:
        return "## 🔍 Side-by-Side Comparison\n\nNo suggested improvements found.\n"

    return (
        "## 🔍 Side-by-Side Comparison\n\n"
        "### Original Code\n"
        "```python\n"
        f"{original}\n"
        "```\n\n"
        "### Suggested Improvement\n"
        "```python\n"
        f"{suggested}\n"
        "```\n"
    )


# ---------------------- Streamlit UI ----------------------
st.set_page_config(page_title="Empathetic Code Reviewer", layout="wide")
st.title("Empathetic Code Reviewer (LangChain + Gemini)")

st.markdown(
    "Upload a JSON file (or use default **input.json**) with `code_snippet` and `review_comments`. "
    "Generates a supportive Markdown review and shows side-by-side code improvements."
)

uploaded_file = st.file_uploader("Upload input.json", type=["json"])

with st.sidebar:
    st.header("Settings")
    model_name = st.selectbox("Gemini Model", ["gemini-1.5-flash", "gemini-1.5-pro"])
    temperature = st.slider("Temperature", 0.0, 1.0, 0.3, 0.1)

# ---------------------- Input Handling ----------------------
payload = None
if uploaded_file:
    payload = json.load(uploaded_file)
else:
    default_path = Path("input.json")
    if default_path.exists():
        st.info("Using default input.json")
        with default_path.open("r", encoding="utf-8") as f:
            payload = json.load(f)
    else:
        st.warning("Please upload a JSON file or provide input.json")
        st.stop()

code_snippet = payload.get("code_snippet", "")
review_comments = payload.get("review_comments", [])

# ---------------------- Generate Report ----------------------
if st.button("Generate Report"):
    with st.spinner("Generating empathetic code review report..."):
        markdown_report = generate_report(
            code_snippet=code_snippet,
            review_comments=review_comments,
            model_name=model_name,
            temperature=temperature,
        )

    # Extract suggested improvement
    suggested_code = extract_suggested_code(markdown_report)

    # Build diff markdown (for output file)
    diff_markdown = build_markdown_diff(code_snippet, suggested_code)

    # Display Report
    st.success("Report generated!")
    tabs = st.tabs(["Full Report", "Diff View"])

    with tabs[0]:
        st.markdown(markdown_report, unsafe_allow_html=True)

    with tabs[1]:
        st.subheader("Side-by-Side Comparison")
        if suggested_code:
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Original Code")
                st.code(code_snippet, language="python")
            with col2:
                st.subheader("Suggested Improvement")
                st.code(suggested_code, language="python")
        else:
            st.info("No suggested code improvements found.")

    # Save Output
    final_output = markdown_report + "\n\n" + diff_markdown
    output_path = Path("output.md")
    output_path.write_text(final_output, encoding="utf-8")
    st.info(f"Report with diff saved to {output_path.resolve()}")
    st.download_button("Download Report", final_output, "review_report.md")
