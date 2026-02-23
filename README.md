# doc-writer

Generate and grade documentation for Python source files using Claude.

`doc-writer` sends a Python file to Claude and returns the generated documentation. A built-in critic then grades the output across three dimensions — completeness, accuracy, and navigability — and returns structured feedback with per-dimension scores.
![quick view](assets/image.png)

## How it works

1. **Write** – `write_docs()` reads a prompt from `src/doc_writer/prompts/` and sends your source file to Claude, returning the generated documentation as a string.
2. **Grade** – `grade()` evaluates the documentation against the original source using a structured grading rubric and returns a `DocGrade` with scores and improvement suggestions.
3. **Compare** – Three prompt versions (`v1`, `v2`, `v3`) let you experiment with increasingly detailed instructions and compare the quality of each output using the critic.

## Getting started

**Prerequisites:** [uv](https://docs.astral.sh/uv/) and an [Anthropic API key](https://console.anthropic.com/).

```bash
# Clone and install
git clone <repo-url>
cd doc_writer
uv sync

# Set your API key
export ANTHROPIC_API_KEY="sk-..."
```

## Usage

### In Python

```python
import doc_writer as dw
from doc_writer.critic import grade
from pathlib import Path

source_path = Path("my_module.py")

# Generate documentation (v1, v2, or v3)
docs = dw.write_docs(source_path, prompt_version="v3")
print(docs)

# Grade the output
source_code = source_path.read_text()
result = grade(source_code, docs, prompt_version="v3")

print(f"Score:        {result.score}/10")
print(f"Completeness: {result.completeness_score}/10")
print(f"Accuracy:     {result.accuracy_score}/10")
print(f"Navigability: {result.navigability_score}/10")
print(f"Feedback:     {result.overall_feedback}")
```

### In the notebook

Open `rough.ipynb` to run the full write → grade workflow interactively:

```bash
uv run jupyter notebook rough.ipynb
```

## Prompt versions

| Version | Description |
|---------|-------------|
| `v1` | Minimal — instructs the writer to produce clear, concise documentation. |
| `v2` | Structured — adds required sections (Overview, Usage, Parameters, Returns, Raises, Examples, Notes). |
| `v3` | Formatted — extends v2 with explicit Markdown rules: `##` headings, parameter tables, fenced code blocks. |

## Project structure

```
src/doc_writer/
├── __init__.py        # write_docs() — generates documentation
├── critic.py          # grade() — evaluates documentation quality
└── prompts/
    ├── v1.md
    ├── v2.md
    └── v3.md
rough.ipynb            # interactive experimentation notebook
```

## Grading dimensions

The critic scores documentation on three dimensions (0–10 each), averaged into an overall score:

- **Completeness** — covers all public APIs, parameters, return values, exceptions, and includes a runnable example.
- **Accuracy** — every statement is technically correct relative to the source.
- **Navigability** — logical structure with clear headings, so readers can find what they need without reading everything.
