"""doc-writer: generate documentation for Python source files using Claude."""

from pathlib import Path

import anthropic


def write_docs(file_path: str | Path, prompt_version: str = "v1") -> str:
    """Generate documentation for a Python source file.

    Reads the prompt from ``src/doc_writer/prompts/{prompt_version}.md``,
    sends the file contents to Claude, and returns the generated documentation.

    Args:
        file_path: Path to the Python source file to document.
        prompt_version: Which prompt to use (``"v1"``, ``"v2"``, or ``"v3"``).

    Returns:
        The generated documentation as a string.

    Raises:
        FileNotFoundError: If ``file_path`` or the prompt file does not exist.
    """
    file_path = Path(file_path)
    if not file_path.exists():
        raise FileNotFoundError(f"Source file not found: {file_path}")

    prompt_path = Path(__file__).parent / "prompts" / f"{prompt_version}.md"
    if not prompt_path.exists():
        raise FileNotFoundError(f"Prompt not found: {prompt_path}")

    system_prompt = prompt_path.read_text(encoding="utf-8")
    source_code = file_path.read_text(encoding="utf-8")

    client = anthropic.Anthropic()
    response = client.messages.create(
        model="claude-3-haiku-20240307",
        max_tokens=4096,
        system=system_prompt,
        messages=[
            {"role": "user", "content": f"```python\n{source_code}\n```"},
        ],
    )

    return "".join(block.text for block in response.content if block.type == "text")
