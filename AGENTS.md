# Phoenix Memory System - Agent Instructions

## Cursor Cloud specific instructions

### Project Overview

Pure Python modular system (48 modules) with SQLite storage. No external services required. See `.cursorrules` for module structure conventions and `BACKGROUND_AGENTS_GUIDE.md` for module assignment details.

### Environment

- **Python 3.12** with `PYTHONPATH=/workspace` (required for cross-module imports).
- **PATH**: Ensure `$HOME/.local/bin` is on PATH for `pytest`, `flake8`, `black`, etc.
- Dependencies are installed via pip (see update script); there is no root-level `requirements.txt` — each module under `modules/` has its own.

### Running Tests

- Module directories use hyphenated names (e.g., `UI-01`) which are **not valid Python package names**. The `__init__.py` files use relative imports that break pytest's collection.
- **Use `python3 -m unittest <test_module>` from inside each module directory** instead of pytest. Example:
  ```
  cd modules/DF-01 && python3 -m unittest test_df_01 -v
  ```
- Alternatively, pytest works for modules whose `__init__.py` does not use relative imports (e.g., DF-01):
  ```
  cd modules/DF-01 && python3 -m pytest test_df_01.py -v
  ```

### Running the Web Dashboard (UI-01)

```
cd modules/UI-01 && python3 -c "from ui_01 import WebDashboard; d = WebDashboard(host='0.0.0.0', port=3000); d.start(); import signal; signal.pause()"
```

Serves on port 3000 with API at `/api/status`, `/api/analytics`, `/api/search`, `/api/alerts`, `/api/data` (POST).

### Linting

```
flake8 modules/ --max-line-length=120
```

Pre-existing style warnings exist; they are not blocking.

### Modules with passing test suites

DF-01, DF-02, DF-03, DF-04, EN-01, EN-02, IT-01, IT-02, IT-03, UI-01 (10 modules). Other complete modules (DF-05, DF-06, DF-07, AI-01, AI-03, AI-09, IT-04) have pre-existing test failures in the code itself.
