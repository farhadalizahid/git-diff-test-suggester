# git-diff-test-suggester

A small CI-style tool that looks at the Python files changed in a Git repository, analyzes their structure, and asks a local AI model (Ollama) to suggest pytest test cases for them.

Everything runs locally. No cloud API and no API key are needed.

## How it works


git diff  →  code_analyzer.py  →  test_suggester.py (Ollama)  →  suggestions/*.md
 (what changed)   (read structure)      (ask AI for tests)          (saved output)


1. *pipeline.py* asks Git which .py files changed (modified and new files, tests excluded).
2. *code_analyzer.py* reads each file with Python's ast module and extracts functions, arguments, branches, raised exceptions, and source code. No AI is used here.
3. *test_suggester.py* builds a prompt from that structure and sends it to Ollama.
4. *pipeline.py* prints the suggestions and saves them in the suggestions/ folder.

## Project structure


ci_test/
├── sample_project/
│   └── calculator.py        # example code to analyze
├── src/
│   ├── code_analyzer.py     # structure extraction (ast)
│   ├── test_suggester.py    # Ollama client + prompt builder
│   └── pipeline.py          # controller: git → analyzer → suggester → output
├── tests/
│   └── test_analyzer.py     # pytest tests for the analyzer
├── requirements.txt
└── README.md


## Requirements

- Python 3.9+
- Git
- [Ollama](https://ollama.com) running locally with at least one model pulled
- pytest (only for running the tests)

## Setup

bash
git clone https://github.com/farhadalizahid/git-diff-test-suggester.git
cd git-diff-test-suggester

pip install -r requirements.txt

ollama serve &
ollama pull llama3.2:1b
export OLLAMA_MODEL=llama3.2:1b


## Usage

Run the pipeline on any Git repository that has at least one commit:

bash
python3 src/pipeline.py --repo /path/to/your/repo


Options:

| Option   | Default       | Meaning                                              |
|----------|---------------|------------------------------------------------------|
| --repo | .           | Path to the Git repository to check                  |
| --base | HEAD        | Compare against this commit (HEAD~1 = last commit) |
| --out  | suggestions | Folder where suggestions are saved                   |

Examples:

bash
# Uncommitted changes
python3 src/pipeline.py --repo ~/myrepo

# Everything changed in the last commit
python3 src/pipeline.py --repo ~/myrepo --base HEAD~1


Analyze a single file without AI:

bash
python3 src/code_analyzer.py sample_project/calculator.py


## Example output


=== calculator.py ===
<pytest suggestions from the model>
[saved to suggestions/calculator.py.md]


## Configuration

| Environment variable | Default                                | Meaning                   |
|----------------------|----------------------------------------|---------------------------|
| OLLAMA_MODEL       | llama3.2                             | Ollama model to use       |
| OLLAMA_URL         | http://localhost:11434/api/generate  | Ollama server address     |

Small models (for example llama3.2:1b) are fast but give basic suggestions. Larger models such as codellama:7b or qwen2.5-coder:7b give better results if your machine has enough RAM.

## Run the tests

bash
pytest tests/test_analyzer.py


## Limitations

- Only top-level analysis of normal function parameters; *args, **kwargs, and keyword-only parameters are not listed.
- Suggestion quality depends on the model. Always review AI-generated tests before using them.
- The repository must have at least one commit.
