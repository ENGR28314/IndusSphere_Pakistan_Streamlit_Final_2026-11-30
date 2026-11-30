# Streamlit Cloud catalog-path fix

This package includes each CSV catalog in both `data/` and the project root.
The catalog loader first checks `data/<filename>` and then checks the project
root. This supports normal GitHub repository uploads as well as uploads where
the nested `data/` folder was accidentally omitted.

## Important GitHub upload instruction
Extract this ZIP and upload the **contents of the `IndusSphere_Pakistan` folder**
to the repository root (the same level as `app.py`). Do not upload only `app.py`
and Python modules. Keep `data/` if possible; the root-level CSV copies are
additional fallbacks.

In Streamlit Cloud, set the main file path to `app.py` if the repository root
contains `app.py`.
