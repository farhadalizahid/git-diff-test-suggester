"""Takes the analyzer output and asks Ollama (local AI) for test ideas."""
import json
import os
import urllib.request

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/generate")
MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:0.5b")


def build_prompt(filename: str, analysis: dict) -> str:
    parts = [
        f"You are a senior Python tester. File: {filename}",
        "Suggest pytest test cases for each function below.",
        "Cover normal cases, edge cases and error cases. "
        "Return runnable pytest code.\n",
    ]
    for fn in analysis["functions"]:
        parts.append(
            f"Function: {fn['name']}({', '.join(fn['args'])})\n"
            f"Branches: {fn['branches']} | Raises: {fn['raises'] or 'none'}\n"
            f"Code:\n{fn['source']}\n"
        )
    return "\n".join(parts)


def suggest_tests(filename: str, analysis: dict) -> str:
    if not analysis["functions"]:
        return "No functions found, nothing to test."
    payload = json.dumps(
        {"model": MODEL, "prompt": build_prompt(filename, analysis), "stream": False}
    ).encode()
    req = urllib.request.Request(
        OLLAMA_URL, data=payload, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=300) as resp:
        return json.loads(resp.read())["response"]
