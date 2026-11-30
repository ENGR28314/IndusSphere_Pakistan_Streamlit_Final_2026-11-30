# GitHub and Streamlit Cloud upload guide

## Important: preserve the folder structure

Extract this ZIP first. Upload the **contents** of the `IndusSphere_Pakistan` project folder to the repository root, preserving folders exactly as extracted. Do not upload only a flattened selection of files.

The repository root must contain `app.py`, `requirements.txt`, `.gitignore`, and these folders:
- `assets/` (includes `engineer_portrait.jpg` and `dashboard_reference.webp`)
- `data/` (catalog CSV files)
- `.streamlit/` (includes `config.toml`)
- `src/` (application package)
- `tests/` (test source files)

The app also has a portrait fallback for a root-level `engineer_portrait.jpg`, but the recommended canonical location is `assets/engineer_portrait.jpg`.

## Streamlit Cloud settings
- Repository: your IndusSphere Pakistan GitHub repository
- Branch: `main`
- Main file path: `app.py`

After committing the files, reboot the Streamlit app.

## Do not upload generated files
Do not upload `__pycache__/`, `.pytest_cache/`, `*.pyc`, `.venv/`, `venv/`, or `.streamlit/secrets.toml`.
Keep `.gitignore`, `requirements.txt`, source `.py` files, required CSV data, and required assets.

## If files were already uploaded to the repository
Uploading this ZIP's files does not automatically delete old files already tracked by GitHub. Remove old `*.pyc` files and obsolete root-level duplicates manually or with Git, while retaining the `.py` source files.
