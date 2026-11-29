"""Claude Code backend for PaperOrchestra.

Copied into ``<paper-orchestra>/utils/`` by ``patch_backend.py``. Every Gemini
text call (``call_gemini_with_contents``) is routed here when
``PO_BACKEND=claude``. The prompt goes to ``claude -p`` on stdin; images and
PDFs are written to a temporary folder and read with Claude Code's Read tool.
A Google Search tool request becomes WebSearch/WebFetch.

Environment:
    PO_CLAUDE_MODEL      model id (default ``claude-opus-5-5``)
    PO_CLAUDE_BIN        claude executable (default ``claude``)
    PO_CLAUDE_MAX_TURNS  tool turns per call (default 40)
    PO_CLAUDE_TIMEOUT    seconds per call (default 1800)
"""

import json
import mimetypes
import os
import shutil
import subprocess
import tempfile
import time

DEFAULT_MODEL = "claude-opus-5-5"


def use_claude() -> bool:
    return os.environ.get("PO_BACKEND", "").lower() == "claude"


def _flatten(contents, tmpdir):
    """Turn Gemini contents (str, Part, Content or lists of them) into text."""
    chunks, files = [], []

    def add(item):
        if item is None:
            return
        if isinstance(item, str):
            chunks.append(item)
        elif isinstance(item, (list, tuple)):
            for x in item:
                add(x)
        elif getattr(item, "parts", None) is not None:  # types.Content
            add(item.parts)
        elif getattr(item, "text", None) is not None:  # types.Part text
            chunks.append(item.text)
        elif getattr(item, "inline_data", None) is not None:
            blob = item.inline_data
            ext = mimetypes.guess_extension(blob.mime_type or "") or ".bin"
            path = os.path.join(tmpdir, f"attachment_{len(files) + 1}{ext}")
            with open(path, "wb") as fh:
                fh.write(blob.data)
            files.append(path)
        else:
            raise TypeError(f"Unsupported content part: {type(item)!r}")

    add(contents)
    text = "\n\n".join(chunks)
    if files:
        listing = "\n".join(f"- {p}" for p in files)
        text = (
            "Attached files (open each one with the Read tool before answering):\n"
            f"{listing}\n\n{text}"
        )
    return text


def _wants_search(generation_configs) -> bool:
    tools = (generation_configs or {}).get("tools") or []
    return any(getattr(t, "google_search", None) is not None for t in tools)


def run_claude(prompt, system=None, allow_search=False, cwd=None) -> str:
    model = os.environ.get("PO_CLAUDE_MODEL", DEFAULT_MODEL)
    tools = "Read,WebSearch,WebFetch" if allow_search else "Read"
    cmd = [
        os.environ.get("PO_CLAUDE_BIN", "claude"),
        "-p",
        "--model", model,
        "--output-format", "json",
        "--tools", tools,
        "--allowedTools", tools,
        "--max-turns", os.environ.get("PO_CLAUDE_MAX_TURNS", "40"),
        "--strict-mcp-config",
        "--no-session-persistence",
        "--settings", json.dumps({"disableAllHooks": True}),
    ]
    if cwd:
        cmd += ["--add-dir", cwd]
    if system:
        cmd += ["--append-system-prompt", system]
    proc = subprocess.run(
        cmd,
        input=prompt,
        capture_output=True,
        text=True,
        cwd=cwd,
        timeout=int(os.environ.get("PO_CLAUDE_TIMEOUT", "1800")),
    )
    if proc.returncode != 0 and not proc.stdout.strip():
        raise RuntimeError(f"claude exited {proc.returncode}: {proc.stderr[-2000:]}")
    out = json.loads(proc.stdout)
    if out.get("is_error") or out.get("subtype", "success") != "success":
        raise RuntimeError(f"claude error: {str(out)[:2000]}")
    return out["result"]


def call_claude_with_contents(
    contents,
    model_name,
    result_parsing_func,
    generation_configs=None,
    check_parsed_response_not_none=True,
    max_retries=5,
    base_interval_sec=5,
):
    """Drop-in for ``call_gemini_with_contents``; same return shape."""
    generation_configs = generation_configs or {}
    system = generation_configs.get("system_instruction")
    if system is not None and not isinstance(system, str):
        system = str(system)
    raw_response = parsed_response = None
    for attempt in range(max_retries):
        tmpdir = tempfile.mkdtemp(prefix="po_claude_")
        try:
            prompt = _flatten(contents, tmpdir)
            raw_response = run_claude(
                prompt,
                system=system,
                allow_search=_wants_search(generation_configs),
                cwd=tmpdir,
            )
            parsed_response = result_parsing_func(raw_response)
            if check_parsed_response_not_none:
                assert parsed_response is not None, (
                    f"Parsed response is None, raw response:\n{raw_response}"
                )
            return {"raw_response": raw_response, "parsed_response": parsed_response}
        except Exception as e:  # noqa: BLE001 - mirror upstream retry loop
            print(f"Warning: Claude call failed (attempt {attempt + 1}/{max_retries}): {e}")
            if attempt + 1 == max_retries:
                raise
            time.sleep(base_interval_sec * 2**attempt)
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)
    return {"raw_response": raw_response, "parsed_response": parsed_response}
