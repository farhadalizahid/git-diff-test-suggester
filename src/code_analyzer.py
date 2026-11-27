"""Reads Python code and extracts its structure (no AI here)."""
import ast
from pathlib import Path


def _raised_exceptions(node):
    names = []
    for n in ast.walk(node):
        if isinstance(n, ast.Raise) and n.exc is not None:
            exc = n.exc.func if isinstance(n.exc, ast.Call) else n.exc
            names.append(ast.unparse(exc))
    return names


def _analyze_function(node, source):
    branch_types = (ast.If, ast.For, ast.While, ast.Try)
    return {
        "name": node.name,
        "args": [a.arg for a in node.args.args],
        "lineno": node.lineno,
        "has_return": any(
            isinstance(n, ast.Return) and n.value is not None
            for n in ast.walk(node)
        ),
        "branches": sum(isinstance(n, branch_types) for n in ast.walk(node)),
        "raises": _raised_exceptions(node),
        "docstring": ast.get_docstring(node),
        "source": ast.get_source_segment(source, node),
    }


def analyze_source(source: str) -> dict:
    tree = ast.parse(source)
    functions = [
        _analyze_function(node, source)
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    functions.sort(key=lambda f: f["lineno"])
    return {"functions": functions}


def analyze_file(path) -> dict:
    return analyze_source(Path(path).read_text(encoding="utf-8"))


if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(analyze_file(sys.argv[1]), indent=2))
