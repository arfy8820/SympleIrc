# TESTING AND DEVELOPMENT

Activate `.venv` as described in [Run from source](../../README.md#run-from-source). Install the development tools with
`python -m pip install pytest ruff "pyright[nodejs]"`. If you use uv, the
equivalent is `uv pip install --group dev`. From the project folder, run:

    python check.py
    python check.py --fix
    python -m unittest discover -s tests
    python -m pytest
    python release_check.py

`check.py` runs formatting, linting, type checking and the unittest suite.
The tests use temporary settings and a local test server. The release check
opens the app briefly to exercise the real window and startup path. Run both
from a signed-in desktop session on macOS.

GitHub runs the tests too, on Windows, macOS and Linux, for every pull request
and every push to main. The results are on the project's Actions page. It only
tests, and cannot change or publish anything. On Linux it uses wxPython 4.2.5,
as 4.3.2 has no ready-made copy for Linux.

The optional pre-commit hook uses the project's `.venv` to check the
staged snapshot. Enable it with `git config core.hooksPath hooks`.
