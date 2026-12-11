---
name: tooling
description: `tooling` is the implementation package behind the public `tools.py` compatibility facade
---
## Overview
`tooling` is the implementation package behind the public `tools.py` compatibility facade. It provides the agent (Orchestrator) with its full capability set: filesystem access, subprocess execution, shell/command0line access, content search, skill discovery, voice generation, context self-management (CLM), and **local** web research (fetch, search, crawl, and &ndash; via the self-hosted minicrawl engine &ndash; JS rendering and evidence-grade extraction; no keys, no cloud, no third-party dependency). Its design philosophy is that **tool failures are returned to the model as readable text** so the model can read the error and recover, rather than exceptions progating into the loop.

## Source of truth
- **Package**: `tooling/` (12 modules).
- **Facade**: `tools.py` re-exports the public API for backward compatibility.
- **Consumers**: `The_Orchestrator/loop.py` (drives tool calls, applies `edit_context` to `AgentState`), `backends.py` (serializes schemas for Ollama or Claude).

## Module map 
| Module | Contents |
| ---| --- |
| `constants.py` | `REPOSITORY_ROOT`, `SKILLS_DIR` (repo root / `skills`), output limits: `MAX_READ_CHARS`, `MAX_RUN_CHARS`, `MAX_LINT_CHARS`. |
| `registry.py` | `TOOL_FUNCTIONS`: single -> implementation dict for all tools (import-time sync guard vs `TOOL_SCHEMA`). |
| `schema.py` | `TOOL_SCHEMA`: backend-neutral OpenAI-style function schemas (name, description, parameters, required). |
| `filesystem.py` | `list_directory`, `read_file`, (bounded at `MAX_READ_CHARS`), `write_file` (creates parent dirs, UTF-8). |
| `execution.py` | `run_python` (subprocess, 120 s timeout, output bounded at `MAX_RUN_CHARS`), `run_linter_check` (RUFF then Pylint, 300 s timeout each, bounded reports). |
| `shell.py` | `run_command` (shell=True, default 120 s timeout, max command length 4000 chars, output bounded at `MAX_RUN_CHARS`). `glob_files` and `grep_files` (case-insensitive substring search, skip noise noise dirs, `__pycache__`/`.git`/`venv`/`node_modules`/caches, default max 400 results). |
| `skills.py` | `skill_index`: lists `skills/*/SKILL.md` with frontmatter summary. |
| `voice.py` | `create_optimus_voice_track`: lazy-imports `The_Voice.optimus_pipeline`, generates a Kokoro WAV (default voice `af_nicole`, speed `0.92`) then applies Optimus RVC conversion (default pitch `0`, index_rate `0.75`); returns source + converted WAV paths. |
| `context.py` | Context Language Model (CLM) capability: `edit_context` (validates a full replacement message list, applies to `AgentState` when passed by the Orchestrator loop, refuses empty results) and `view_context` (read-only boundede render, 600 chars/message preview). |
| `research.py` | Local, stdlib-only web research (no key, no cloud): `web_fetch` (GET a URL, strip HTML)
| `webrender.py` |

## Tool inventory (name -> behavior)
| Tool | Behavior/Description |
| --- | --- |
| `list_directory(path)` | Immediate directory entries, or `Error:` text. |