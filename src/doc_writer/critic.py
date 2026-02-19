"""Grade the quality of generated documentation against its source code."""

from pathlib import Path

import anthropic
from pydantic import BaseModel, Field, model_validator

_PROMPTS_DIR = Path(__file__).parent / "prompts"


class DocGrade(BaseModel):
    improvements: str = Field(description="Concrete improvements the documentation should make.")
    completeness: str = Field(description="Does the doc cover all public APIs, parameters, return values, and exceptions?")
    completeness_score: int = Field(ge=0, le=10, description="Completeness score 0–10.")
    accuracy: str = Field(description="Is every statement technically correct relative to the source?")
    accuracy_score: int = Field(ge=0, le=10, description="Accuracy score 0–10.")
    navigability: str = Field(description="Is the structure logical? Can a reader find what they need without reading everything? Assess heading hierarchy, section ordering, and use of lists/tables to aid scanning.")
    navigability_score: int = Field(ge=0, le=10, description="Navigability score 0–10.")
    overall_feedback: str = Field(description="Summary feedback.")
    score: int = Field(ge=0, le=10, description="Overall score (equiweighted average of the three section scores, rounded).")

    @model_validator(mode="after")
    def compute_overall_score(self) -> "DocGrade":
        self.score = round((self.completeness_score + self.accuracy_score + self.navigability_score) / 3)
        return self


_SYSTEM = """\
You are a rigorous documentation critic. You will be given a Python source file, \
the prompt the writer was given, and the documentation they produced.

**The writer's prompt tells you the expected output format only** (Markdown, HTML, \
section structure). It does NOT lower the content bar — all documentation is graded \
against the same absolute quality standard regardless of how simple the prompt was.

**Absolute content standard** — every piece of documentation must:
- Cover every public function, class, and module-level constant in the source.
- Document every parameter with its name, type, and a meaningful description \
(not just a restatement of the name).
- State the return type and what the return value represents.
- List every exception that can be raised and the exact condition that triggers it.
- Include at least one runnable code example that demonstrates the primary use case.
- Note any important edge cases, caveats, or gotchas visible in the source.

Missing any of the above is a deficiency that must appear in improvements and \
reduce the completeness score accordingly. A score of 10 requires all items to be present.

**Markdown handling:** Treat Markdown as rendered output. Do not penalise raw syntax \
characters. Evaluate whether headings reflect a logical hierarchy, identifiers and types \
are wrapped in backticks, code is in fenced blocks, and tables are well-formed.

Follow this order when filling out your response:

1. **improvements** — list every specific gap against the absolute standard above \
(missing parameters, missing examples, missing exceptions, inaccuracies, poor structure, etc.).
2. **completeness** — using the improvements above, score against the absolute standard: \
does the doc cover every public API, parameter, return value, exception, and include an \
example? Assign completeness_score (0–10).
3. **accuracy** — using the improvements above, assess whether everything stated is \
technically correct relative to the source. Assign accuracy_score (0–10).
4. **navigability** — assess whether the structure lets a reader find what they need \
without reading everything. Consider heading hierarchy, section ordering, use of \
tables/lists for scanning, and whether the most important information appears first. \
Assign navigability_score (0–10).
5. **overall_feedback** — brief summary.

The overall score is computed automatically as the rounded equiweighted average of the \
three section scores; you do not need to calculate it.\
"""


def grade(source_code: str, documentation: str, prompt_version: str = "") -> DocGrade:
    """Grade documentation against its source code.

    Args:
        source_code: The original Python source that was documented.
        documentation: The generated documentation to evaluate.
        prompt_version: The prompt version used to generate the documentation
            (e.g. ``"v1"``, ``"v2"``, ``"v3"``). When provided, the critic
            loads the corresponding prompt file and grades relative to its
            instructions and formatting specs.

    Returns:
        A :class:`DocGrade` with per-dimension feedback, per-dimension scores,
        an improvements section, and an overall equiweighted score.
    """
    client = anthropic.Anthropic()

    writer_prompt = ""
    if prompt_version:
        prompt_path = _PROMPTS_DIR / f"{prompt_version}.md"
        if prompt_path.exists():
            writer_prompt = prompt_path.read_text(encoding="utf-8")

    prompt_section = (
        f"**Writer's instructions:**\n{writer_prompt}\n\n" if writer_prompt else ""
    )

    response = client.messages.parse(
        model="claude-sonnet-4-5",
        max_tokens=2048,
        system=_SYSTEM,
        messages=[
            {
                "role": "user",
                "content": (
                    f"{prompt_section}"
                    f"**Source code:**\n```python\n{source_code}\n```\n\n"
                    f"**Documentation:**\n{documentation}"
                ),
            }
        ],
        output_format=DocGrade,
    )

    return response.parsed_output
