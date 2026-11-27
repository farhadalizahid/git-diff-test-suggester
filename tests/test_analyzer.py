import sys
from pathlib import Path

sys.path.insert(0, str(Path(_file_).resolve().parent.parent / "src"))

from code_analyzer import analyze_file, analyze_source  # noqa: E402

CALCULATOR = Path(_file_).resolve().parent.parent / "sample_project" / "calculator.py"


def test_finds_all_functions():
    result = analyze_file(CALCULATOR)
    names = [f["name"] for f in result["functions"]]
    assert names == ["add", "subtract", "divide"]


def test_detects_arguments():
    result = analyze_file(CALCULATOR)
    divide = result["functions"][2]
    assert divide["args"] == ["a", "b"]


def test_detects_branch_and_raise():
    result = analyze_file(CALCULATOR)
    divide = result["functions"][2]
    assert divide["branches"] == 1
    assert divide["raises"] == ["ValueError"]


def test_empty_file_does_not_crash():
    assert analyze_source("") == {"functions": []}
