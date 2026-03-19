# Employee Management Streamlit App

Modern CRUD interface for managing employee data with persistent browser storage built on Streamlit.

## Features
- Add, edit, and delete employee records (ID, name, salary, designation).
- Data stored in browser `localStorage` via `streamlit-javascript`, so refreshes and browser restarts keep your table intact.
- Read-only table with per-row edit/delete controls.
- Animated glassmorphism UI to deliver a modern feel.

## Project Structure
```
app.py              # Main Streamlit application
requirements.txt    # Python dependencies
README.md           # Setup and usage guide (this file)
```

## Getting Started
1. Create/activate a Python 3.9+ virtual environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Launch the Streamlit app:
   ```bash
   streamlit run app.py
   ```

The app opens in your browser. Add employees using the form and manage them from the table below it.

## How Local Storage Works
- The app uses `streamlit-javascript` to execute small snippets of JavaScript that read/write `window.localStorage`.
- Records persist across browser refreshes because updates are synced to localStorage every time you add, edit, or delete.

## Notes
- For the best experience, run the app in a modern Chromium-based browser (Chrome/Edge).
- If localStorage is cleared manually, the app recreates an empty dataset automatically.

