# Python Project Setup (src layout)

## 1. Create & activate virtual environment

python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate


## 2. Install project (editable mode)

Upgrade pip (recommended):
python -m pip install --upgrade pip

From project root:
pip install -e .

This makes the package under `src/<package_name>/` importable everywhere.


## 3. Importing code

All importable code lives under `src/<package_name>/`.

Example:
from suduuni.utils.extract_from_dom import extract_from_dom

Never import directly from `src`.


## 4. Running tests

Run all tests:
pytest

Run a single test module:
python -m tests.test_file_name

Do NOT run test files directly with:
python tests/test_file_name.py


## 5. Running Python files as modules

Use module execution (dots, no .py):
python -m package.module

Examples:
python -m tests.test_file_name
python -m suduuni.utils.extract_from_dom


## 6. Sanity check (if imports fail)

python -c "import suduuni; print(suduuni.__file__)"

If this works, imports are set up correctly.



