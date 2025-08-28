## Empathetic Code Reviewer

An empathetic, educational code review generator that turns terse review comments into supportive, constructive feedback with explanations, concrete code suggestions, and resource links.

- **Tech**: LangChain, Google Gemini, Streamlit
- **Outputs**: Markdown report, side-by-side comparison in UI, downloadable file
- **Tone**: Calm, kind, and actionable—like a senior mentor

---

### Features
- **Upload or default input**: Reads `input.json` automatically if no file is uploaded
- **Empathetic markdown report**: Positive rephrasing, the "why", suggested code with fenced blocks, and links
- **Side-by-side view (UI)**: Original vs. suggested code (rendered via Markdown)
- **Export**: Saves to `output.md` and provides a download button (`review_report.md`)
- **Models**: Gemini 1.5 Flash (default) or Gemini 1.5 Pro; configurable temperature

---

### Project Structure
```
.
├── code_reviewer.py        # Streamlit app (main)
├── input.json              # Default input (sample)
├── output.md               # Generated report (created after first run)
├── requirements.txt        # Python dependencies
```

---

### Installation & Setup
1) Create and activate a virtual environment (recommended)
```bash
python -m venv venv
source venv/bin/activate   # Windows (WSL/Linux): source venv/bin/activate
                           # Windows PowerShell:  .\venv\Scripts\Activate.ps1
```
if using conda
```bash
conda create -p venv
conda activate venv/
```

2) Install dependencies
```bash
pip install -r requirements.txt
```

3) Provide your Google API key
- Create a `.env` file in the project root (same folder as `code_reviewer.py`).
- Add:
```
GOOGLE_API_KEY=your_api_key_here
```

> The app loads this key automatically at startup. If the key is missing, the app will stop with an error.

---

### Input Format
Provide a JSON file with a code snippet and a list of review comments:
```json
{
  "code_snippet": "def add(a,b):return a+b",
  "review_comments": [
    "Use proper indentation",
    "Function name should follow snake_case"
  ]
}
```
- If you do not upload a file in the UI, the app will use `input.json` from the project folder.

---

### Run the App
```bash
streamlit run code_reviewer.py
```
Then open the local URL shown in the terminal (usually `http://localhost:8501`).

---

### Usage
1) In the app sidebar, choose the Gemini model and temperature.
2) Upload an `input.json` or rely on the default `input.json` in the project.
3) Click "Generate Report".
4) Explore:
   - "Full Report": empathetic markdown review
   - "Diff/Comparison" : original vs suggested code
5) Download the generated file as `review_report.md` or use the automatically saved `output.md` in the project root.

---

### Example Output (Excerpt)
```markdown
### Review Comment: "Use proper indentation"

**Positive Rephrasing:**  
Great start! Just a small formatting tweak will make your code cleaner and easier to read.

**The Why:**  
Consistent indentation improves readability and avoids subtle runtime and version-control issues.

**Suggested Improvement:**
```python
def add(a, b):
    return a + b
```

**Resource Link:** See the official PEP 8 guide on indentation.
```

> The actual report contains one section per original comment and ends with a friendly, holistic summary.

---

### Notes
- The `code_reviewer.py` app builds a tailored prompt that ensures:
  - Positive rephrasing
  - A concise rationale (“The Why”)
  - Concrete code suggestions in fenced `python` blocks
  - Trusted resource links
- The generated markdown is written to `output.md` and also available via a download button.

---

### Troubleshooting
- "GOOGLE_API_KEY not found": Ensure `.env` exists with a valid key and that you restarted the app.
- Import errors: Re-check `pip install -r requirements.txt` in the same environment you use to run Streamlit.
- Rate limits or latency: Try `gemini-1.5-flash` and/or a lower temperature for faster, more concise responses.

---

### License
MIT
