"""Controller: git -> code_analyzer -> test_suggester -> output.

Usage:
    python src/pipeline.py --repo /path/to/your/repo
    python src/pipeline.py --repo /path/to/your/repo --base HEAD~1
"""
import argparse
import os
import subprocess
import sys
import urllib.error
from pathlib import Path

from code_analyzer import analyze_file
from test_suggester import suggest_tests


def git(repo, *args):
    result = subprocess.run(
        ["git", "-C", repo, *args], capture_output=True, text=True, check=True
    )
    return result.stdout.splitlines()


def get_changed_files(repo, base="HEAD"):
    changed = set(git(repo, "diff", "--name-only", base))
    changed |= set(git(repo, "ls-files", "--others", "--exclude-standard"))
    files = []
    for name in sorted(changed):
        p = Path(name)
        if p.suffix != ".py":
            continue
        if "tests" in p.parts or p.name.startswith("test_"):
            continue
        if (Path(repo) / name).exists():
            files.append(name)
    return files


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=".", help="path to the git repo")
    parser.add_argument("--base", default="HEAD", help="compare against this commit")
    parser.add_argument("--out", default="suggestions", help="output folder")
    args = parser.parse_args()

    files = get_changed_files(args.repo, args.base)
    if not files:
        print("No changed Python files found.")
        return 0

    os.makedirs(args.out, exist_ok=True)
    for name in files:
        print(f"\n=== {name} ===")
        analysis = analyze_file(Path(args.repo) / name)
        try:
            suggestions = suggest_tests(name, analysis)
        except urllib.error.URLError:
            print("Cannot reach Ollama. Is it running? (ollama serve)")
            return 1
        print(suggestions)
        out_file = Path(args.out) / (name.replace("/", "_") + ".md")
        out_file.write_text(suggestions, encoding="utf-8")
        print(f"[saved to {out_file}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
