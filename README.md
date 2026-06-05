# Shadowdark Forge

A private local Streamlit prototype for creating Shadowdark-compatible monsters and items from your own PDFs, house rules, and random tables.

The app stores extracted PDF text and all generated content in a local SQLite database. It uses retrieval for page references, but generated monsters/items are original templates and do not reproduce rulebook prose.

## Run

Install dependencies into a local virtual environment:

```powershell
python -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
```

Start the app:

```powershell
& ".\.venv\Scripts\python.exe" -m streamlit run app.py
```

Or double-click:

```text
Start Shadowdark Forge.bat
```

If you have the local launcher executable, you can also double-click:

```text
Shadowdark Forge.exe
```

The launcher starts the local Streamlit server if it is not already running, then opens http://localhost:8501 in your browser.
If Microsoft Edge is installed, it opens Shadowdark Forge in a dedicated app-style window instead of a normal browser tab.

## Notes

- Add PDFs from the sidebar. The provided Shadowdark PDF path is prefilled for convenience.
- Choose `Monster`, then `Manual entry` to enter your own monsters, save them to the library, and export them as Foundry Actors.
- Source references are stored as page numbers and short summaries, not as copied rulebook text.
- Exports are JSON files designed as a first-pass shape for a Foundry VTT module/importer.
- Generation is offline and local-only. It does not call external generation APIs.
- Local database files and generated exports are intentionally ignored by Git.
