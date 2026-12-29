# AI Code Review

![Tests](https://github.com/Jeromejosephh/ai-code-review/actions/workflows/code-review.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![Claude](https://img.shields.io/badge/LLM-Claude-orange)

A multi-agent code review system that runs on every pull request. Three specialist agents (security, performance, style) review the diff in parallel, each grounded in practices retrieved from a knowledge base, and the results are posted back to GitHub as **inline comments on the exact lines** plus a summary report.

**Live demo:** [PR #4](https://github.com/Jeromejosephh/ai-code-review/pull/4), a pull request with deliberate issues and the review it received.

---

## How It Works

```mermaid
flowchart LR
    PR[Pull request opened] --> GA[GitHub Action]
    GA --> D[Fetch diff + changed files]
    D --> L[AST linter]
    D --> R[BM25 retrieval<br/>knowledge base]
    R --> S[Security agent]
    R --> P[Performance agent]
    R --> T[Style agent]
    S & P & T --> SY[Synthesiser]
    L --> SY
    SY --> C[PR review:<br/>inline comments + summary]
```

1. **Diff annotation:** each changed line is tagged with its line number in the new file, so agents can point at exact lines.
2. **AST linter:** deterministic checks on the full changed Python files (missing docstrings, mutable defaults, bare `except`, shadowed built-ins).
3. **Retrieval (RAG):** the diff is turned into a search query (identifiers split from `snake_case` / `camelCase`, plus code-pattern features like f-strings and `shell=True`) and ranked against 36 best practices with BM25. Each agent only receives practices from its own category.
4. **Parallel agents:** security, performance and style agents run concurrently and return structured JSON with file, line, severity, fix and the practice they cite.
5. **Synthesiser:** combines agent and linter findings into one report with an overall score, critical issues and quick wins.
6. **GitHub review:** findings on lines that are part of the diff become inline comments (highest severity first); everything is summarised in the review body. If inline posting fails, it falls back to a single comment.

---

## Features

- Multi-agent review with parallel execution (`ThreadPoolExecutor`)
- Retrieval-augmented prompts using a from-scratch BM25 index over a JSON knowledge base
- Inline PR comments mapped to new-file line numbers
- Deterministic AST linting combined with LLM review
- Evaluation script comparing lint-only output with the full LLM review
- 20 unit tests that run without an API key

---

## Use It In Your Repo

1. Add an `ANTHROPIC_API_KEY` secret in **Settings → Secrets and variables → Actions**.
2. Copy this repo's Python files, `knowledge/` and `requirements.txt` into your repo.
3. Copy `.github/workflows/code-review.yml`.
4. Open a pull request.

Optional: set `REVIEW_MODEL` to use a different Claude model.

## Run Locally

```bash
pip install -r requirements.txt
echo "ANTHROPIC_API_KEY=your-key" > .env

python agents.py        # run the three agents on a sample
python synthesiser.py   # full report on a sample
python evaluate.py      # lint-only vs full review comparison
pytest -q               # tests (no API key needed)
```

---

## Project Structure

```
agents.py            # security / performance / style agents + orchestrator
knowledge_base.py    # BM25 retrieval over knowledge/best_practices.json
knowledge/           # 36 best practices (12 per category)
linter.py            # AST checks with line numbers
diff_utils.py        # patch parsing and line numbering
synthesiser.py       # combines findings into the final report
github_review.py     # fetches the PR, posts inline comments + summary
review_action.py     # GitHub Action entry point
reviewer.py          # single-agent reviewer used by evaluate.py
evaluate.py          # baseline vs full review comparison
tests/               # pytest suite
```

## Tech

Python · Anthropic Claude API · PyGithub · GitHub Actions · BM25 · Python `ast` · pytest
