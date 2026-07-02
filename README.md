# CodeAlpha Language Translation Tool

## 1. Project Title
**Language Translation Tool** — a multi-language text translator with a Streamlit web UI.

## 2. Objective
Build a simple, reliable tool that translates text between 20+ common languages.
It works out-of-the-box with a free translation backend and transparently upgrades
to Microsoft Azure Translator when cloud credentials are provided — without any
code changes.

## 3. Features
- Translate text across 20+ languages (English, Spanish, French, German, Hindi,
  Chinese, Arabic, Russian, Japanese, Korean, Portuguese, Italian, Dutch, Turkish,
  Bengali, Urdu, Tamil, Telugu, Gujarati, Marathi).
- **Auto Detect** source language option.
- Two interchangeable backends:
  - Free **deep-translator (Google)** backend — zero configuration, great for demos.
  - **Microsoft Azure Translator** — used automatically when the
    `AZURE_TRANSLATOR_*` environment variables are set.
- Copy-friendly output area and a caption showing which engine was used and (with
  Azure) the detected source language.
- Friendly validation and error messages — no raw tracebacks, no fake success.
- Clean, modular code: all translation logic lives in `translator_service.py`,
  fully decoupled from the UI.

## 4. Tech Stack
- **Python**
- **Streamlit** — web UI
- **deep-translator** — free Google translation backend
- **requests** — Azure Translator REST API calls
- **python-dotenv** — load configuration from a `.env` file

## 5. Folder Structure
```
CodeAlpha_Language_Translation_Tool/
├── app.py                  # Streamlit UI
├── translator_service.py   # Reusable translation logic (no Streamlit)
├── requirements.txt        # Python dependencies
├── .env.example            # Sample environment configuration
├── .gitignore              # Excludes .env and other local files
└── README.md               # This file
```

## 6. Installation Steps
1. (Recommended) Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. Install the dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. (Optional) To use Azure Translator instead of the free demo backend, copy the
   sample environment file and fill in your Azure credentials:
   ```powershell
   Copy-Item .env.example .env
   ```
   Then edit `.env` and set `AZURE_TRANSLATOR_KEY`, `AZURE_TRANSLATOR_REGION`, and
   `AZURE_TRANSLATOR_ENDPOINT`.

## 7. Run Command
```powershell
streamlit run app.py
```

## 8. Input and Output
- **Input:** free-form text, a source language (or *Auto Detect*), and a target
  language chosen from the dropdowns.
- **Output:** the translated text shown in a copy-friendly box, plus a caption
  noting which engine performed the translation and — when using Azure — the
  detected source language.

Example: entering `Hello, how are you?` with source *Auto Detect* and target
*Hindi* returns the Hindi translation of the sentence.

## 9. Screenshots
_Add screenshots here after running._

## 10. Known Limitations
- The free deep-translator (Google) backend cannot report a detected source
  language, so *Detected source language* only appears when Azure is active.
- The free backend depends on an unofficial public endpoint and may rate-limit or
  fail for very long inputs; Azure Translator is recommended for production use.
- Very large blocks of text are sent in a single request and are not chunked.
- Translation quality depends entirely on the underlying backend.

## 11. Future Improvements
- Automatic text chunking for long documents.
- Language auto-detection display for the free backend.
- Batch/file translation (`.txt`, `.csv`) support.
- Text-to-speech playback of the translated result.
- History of recent translations within a session.

## 12. CodeAlpha Submission Note
This project was built for the **CodeAlpha Artificial Intelligence Internship —
Task 1: Language Translation Tool**.

**Security note:** No API keys or secrets are committed to the repository. All
credentials are read from environment variables / a local `.env` file, which is
excluded from version control via `.gitignore`.
