# SEBAL Agentic Assessment Center

The SEBAL page now includes selectable analysis presets and a custom-question input.
The CrewAI assessment accepts CSV, Excel, PDF, text and Markdown evidence files.
CSV and Excel inputs receive deterministic descriptive summaries (up to 100,000 rows
per file); those summaries are not a new SEBAL computation.

Every generated assessment is instructed to distinguish:
1. Calculations actually performed from uploaded data.
2. Interpretations supported by available datasets.
3. Recommendations that require field verification.

The workflow must label the project **NOT FIELD-VALIDATED** when independent paired
field observations are unavailable. Validation metrics must not be invented. The
agentic workflow requires a configured Groq or OpenAI API key and human-review
acknowledgement. It does not independently run Earth Engine or fetch external data.

Upload the ZIP contents to the GitHub repository root, preserving the existing
folder structure. Set `app.py` as the Streamlit Cloud main file. Configure API keys
using Streamlit Secrets, not committed files.
