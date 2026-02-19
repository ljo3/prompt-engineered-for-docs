"""Run all three prompt versions and produce a side-by-side HTML comparison page."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import markdown as md
import doc_writer as dw
from doc_writer.critic import grade

VERSIONS = ["v1", "v2", "v3"]
SOURCE = Path("csv_to_json.py")
OUTPUT = Path("comparison.html")


def _score_card(result) -> str:
    return f"""
      <div class="score-card">
        <div class="score-big">{result.score}<span class="score-denom">/10</span></div>
        <table class="score-table">
          <tr><td>Completeness</td><td class="score-val">{result.completeness_score}/10</td></tr>
          <tr><td>Accuracy</td>    <td class="score-val">{result.accuracy_score}/10</td></tr>
          <tr><td>Navigability</td><td class="score-val">{result.navigability_score}/10</td></tr>
        </table>
      </div>"""


def _doc_section(docs: str, version: str) -> str:
    rendered = md.markdown(docs, extensions=["tables", "fenced_code"])
    return f'<div class="doc-output">{rendered}</div>'


def _critic_section(result) -> str:
    def esc(text: str) -> str:
        return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    return f"""
      <div class="critic-output">
        <h3>Improvements</h3>
        <p>{esc(result.improvements)}</p>
        <h3>Completeness</h3>
        <p>{esc(result.completeness)}</p>
        <h3>Accuracy</h3>
        <p>{esc(result.accuracy)}</p>
        <h3>Navigability</h3>
        <p>{esc(result.navigability)}</p>
        <h3>Overall feedback</h3>
        <p>{esc(result.overall_feedback)}</p>
      </div>"""


def build_page(results: dict) -> str:
    cols = ""
    for version in VERSIONS:
        docs, grade_result = results[version]
        cols += f"""
    <div class="col">
      <h2 class="version-heading">{version.upper()}</h2>
      {_score_card(grade_result)}
      <h3 class="section-label">Documentation</h3>
      {_doc_section(docs, version)}
      <h3 class="section-label">Critic</h3>
      {_critic_section(grade_result)}
    </div>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Prompt Comparison — {SOURCE.name}</title>
  <style>
    *, *::before, *::after {{ box-sizing: border-box; }}
    body {{
      font-family: sans-serif;
      font-size: 0.95rem;
      line-height: 1.6;
      margin: 0;
      padding: 1.5rem;
      background: #f5f5f5;
      color: #222;
    }}
    h1 {{
      text-align: center;
      margin-bottom: 1.5rem;
      font-size: 1.4rem;
      color: #333;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 1.25rem;
      align-items: start;
    }}
    .col {{
      background: #fff;
      border: 1px solid #ddd;
      border-radius: 8px;
      padding: 1.25rem;
      display: flex;
      flex-direction: column;
      gap: 0.75rem;
    }}
    .version-heading {{
      margin: 0;
      font-size: 1.2rem;
      color: #C4622D;
      border-bottom: 2px solid #C4622D;
      padding-bottom: 0.4rem;
    }}
    .score-card {{
      background: #fafafa;
      border: 1px solid #e0e0e0;
      border-radius: 6px;
      padding: 0.75rem 1rem;
      display: flex;
      align-items: center;
      gap: 1.5rem;
    }}
    .score-big {{
      font-size: 2.5rem;
      font-weight: bold;
      color: #C4622D;
      line-height: 1;
    }}
    .score-denom {{
      font-size: 1rem;
      color: #888;
    }}
    .score-table {{
      border-collapse: collapse;
      font-size: 0.85rem;
      flex: 1;
    }}
    .score-table td {{ padding: 1px 6px; }}
    .score-val {{ font-weight: bold; text-align: right; }}
    .section-label {{
      margin: 0.25rem 0 0;
      font-size: 0.8rem;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: #888;
    }}
    .doc-output {{
      background: #f9f9f9;
      border: 1px solid #e8e8e8;
      border-radius: 4px;
      padding: 0.75rem;
      overflow: auto;
      max-height: 480px;
      font-size: 0.88rem;
    }}
    .doc-output h1, .doc-output h2, .doc-output h3, .doc-output h4 {{
      color: #C4622D;
      font-weight: bold;
      margin: 0.75rem 0 0.25rem;
    }}
    .doc-output h1 {{ font-size: 1.15rem; }}
    .doc-output h2 {{ font-size: 1.05rem; }}
    .doc-output h3 {{ font-size: 0.95rem; }}
    .doc-output pre {{
      margin: 0.5rem 0;
      white-space: pre-wrap;
      word-break: break-word;
      background: #f0f0f0;
      padding: 0.5rem;
      border-radius: 3px;
    }}
    .doc-output table {{
      border-collapse: collapse;
      width: 100%;
      margin: 0.5rem 0;
      font-size: 0.85rem;
    }}
    .doc-output th, .doc-output td {{
      border: 1px solid #ddd;
      padding: 4px 8px;
      text-align: left;
    }}
    .doc-output th {{ background: #f5f5f5; font-weight: bold; }}
    .critic-output {{
      font-size: 0.88rem;
      border-top: 1px solid #eee;
      padding-top: 0.5rem;
    }}
    .critic-output h3 {{
      margin: 0.75rem 0 0.25rem;
      font-size: 0.82rem;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: #555;
    }}
    .critic-output p {{ margin: 0 0 0.5rem; }}
  </style>
</head>
<body>
  <h1>Prompt comparison &mdash; <code>{SOURCE.name}</code></h1>
  <div class="grid">{cols}
  </div>
</body>
</html>
"""


def _run_version(version: str, source_code: str) -> tuple[str, tuple]:
    print(f"[{version}] generating docs...", flush=True)
    docs = dw.write_docs(SOURCE, prompt_version=version)

    print(f"[{version}] grading...", flush=True)
    grade_result = grade(source_code, docs, prompt_version=version)

    print(f"[{version}] score={grade_result.score}/10", flush=True)
    return version, (docs, grade_result)


def main() -> None:
    source_code = SOURCE.read_text(encoding="utf-8")
    results = {}

    with ThreadPoolExecutor(max_workers=len(VERSIONS)) as pool:
        futures = {pool.submit(_run_version, v, source_code): v for v in VERSIONS}
        for future in as_completed(futures):
            version, result = future.result()
            results[version] = result

    html = build_page(results)
    OUTPUT.write_text(html, encoding="utf-8")
    print(f"\nWritten to {OUTPUT.resolve()}")


if __name__ == "__main__":
    main()
