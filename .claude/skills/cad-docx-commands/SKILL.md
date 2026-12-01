---
name: cad-docx-commands
description: Exact uv commands for running cad/ scripts that read params/ (they run outside the build123d MCP sandbox), inspecting their output in the MCP session, and building .docx files. Use when running a cad/ script, checking a part in build123d, or building a Word document.
---

# CAD and .docx commands

- Writing .docx files: `uv run --no-project --python 3.12 --with python-docx python <script>` (no global install needed).
- **CAD scripts that read `params/` run outside the build123d-mcp sandbox**, because the sandbox blocks `os`, `sys` and importing project modules: `uv run --no-project --python 3.12 --with build123d python cad/<part>/<part>.py` (build123d 0.13.0). The script exports STEP/STL. Then inspect them in the MCP session: `import_cad_file`, or `from build123d import import_step` inside `execute`, then render, measure, `analyze_printability`, and boolean overlap checks for fits. Self-contained scripts (like the coupon) can still use `execute_file`. To allow params imports inside the MCP later, add `BUILD123D_ALLOW_IMPORTS` and a `PYTHONPATH` to `params/` in `.mcp.json` (needs a restart).
