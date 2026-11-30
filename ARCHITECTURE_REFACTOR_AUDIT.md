# IndusSphere Pakistan — Architecture & Deployment Improvement Audit

## Changes implemented in this build

1. **Entry-point size reduction:** Removed the embedded base64 creator portrait from `app.py`. The app now loads the same portrait from `assets/engineer_portrait.jpg`. `app.py` was reduced from 995,065 bytes to approximately 177 KB without deleting the dashboard sections.
2. **Incremental package structure:** Moved 12 calculation modules into `src/indussphere/engines/` (hydrology, flood, climate, crop-water, hydraulic risk index, Monte Carlo, and IWT exchange/evidence/timeline/dispute/scenario helpers). Root-level compatibility shims preserve the import names used by the existing dashboard.
3. **Data/code separation:** Externalized the active desert catalog and the supplemental forest, park, and China hydropower catalogs to CSV files under `data/`. Their original Python module names still expose the same DataFrame constants for compatibility.
4. **Asset cleanup:** Removed exact duplicate dashboard-reference images and portrait aliases. Kept the app-used reference image as optimized WebP and retained one compressed portrait. Removed one byte-identical duplicate WAPDA PDF after verifying its SHA-256 matched the retained PDF; updated the telecommunication source list and source note.
5. **Testing:** Moved tests into `tests/`, added test path setup, and added core unit tests for reservoir accounting, flood screening, crop-water requirements, Monte Carlo reproducibility, and IWT documentation-gap helpers.
6. **Deployment/CI:** Added Python 3.11 Streamlit runtime declaration, Dockerfile, Unix startup script, Windows startup script, `.dockerignore`, development requirements, and GitHub Actions CI workflow.

## Validation performed

- Python bytecode compilation: passed for the project.
- Pytest: **19 tests passed** in the build container.
- Duplicate WAPDA PDF: SHA-256 equality verified before removing the second copy.
- Duplicate asset aliases: byte-identical aliases removed after reference checks; active paths updated.
- Archive integrity: checked after packaging.

## Important qualifications / remaining work

- This is a **staged refactor**, not a complete rewrite of the 995 KB monolith into independent Streamlit pages. The navigation and section rendering remain in `app.py` to avoid changing established workflows. The source shrink is primarily from externalizing the portrait image, not from splitting every UI section.
- Twelve core engines have been moved to `src/indussphere/engines/`; many other domain modules remain at the repository root. They should be migrated incrementally with import and behavior tests.
- Only four supplemental catalogs plus the active desert catalog were externalized in this pass. Other inventories still embedded in `data_loader.py`, `expanded_inventory.py`, and domain modules require provenance-aware extraction and schema validation.
- Tiny source files are not necessarily stubs. Some are compact data catalogs or simple screening equations. In particular, `hydraulic_model.py` is a weighted risk index, not a hydraulic solver; the flood module is a rainfall-volume/duration screening proxy; and Monte Carlo samples uncertainty around user-provided risk factors. They are not calibrated basin-scale physical models.
- The project still needs independent scientific calibration, reference datasets, uncertainty validation, and domain review before outputs are used for operational or regulatory decisions.
- Docker image build and Streamlit Cloud deployment were not executed in this environment. CI configuration is included but has not run on GitHub from this session.
- `runtime.txt` previously contained `3.11`; the corrected Streamlit runtime syntax is now `python-3.11`.
