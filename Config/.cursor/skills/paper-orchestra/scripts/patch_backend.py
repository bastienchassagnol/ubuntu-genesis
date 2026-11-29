"""Patch a PaperOrchestra clone to use Claude Code and forbid image generation.

Usage: python patch_backend.py <paper-orchestra dir>

Idempotent. Edits:
- utils/gemini_utils.py: ``call_gemini_with_contents`` routes to Claude when
  PO_BACKEND=claude; ``generate_image_with_gemini`` always raises.
- utils/scholar_utils.py: stop printing the Semantic Scholar key.
- copies claude_backend.py into utils/.
"""

import pathlib
import shutil
import sys

MARK = "# [paper-orchestra skill patch]"

ROUTE = f"""    {MARK}
    from utils.claude_backend import use_claude, call_claude_with_contents
    if use_claude():
        return call_claude_with_contents(
            contents, model_name, result_parsing_func, generation_configs,
            check_parsed_response_not_none, max_retries, base_interval_sec,
        )
"""

NO_IMAGES = f"""    {MARK}
    raise RuntimeError(
        "Image generation is disabled: use the project's own figures."
    )
"""


def insert_after_docstring(src: str, func: str, block: str) -> str:
    start = src.index(f"def {func}(")
    doc = src.index('"""', src.index(")", start))
    doc_end = src.index('"""', doc + 3) + 3
    line_end = src.index("\n", doc_end) + 1
    return src[:line_end] + block + src[line_end:]


def main(root: pathlib.Path) -> None:
    gem = root / "utils" / "gemini_utils.py"
    src = gem.read_text()
    if MARK not in src:
        src = insert_after_docstring(src, "call_gemini_with_contents", ROUTE)
        src = insert_after_docstring(src, "generate_image_with_gemini", NO_IMAGES)
        gem.write_text(src)

    s2 = root / "utils" / "scholar_utils.py"
    s2src = s2.read_text()
    leak = 'print(f"Using S2 API Key: {S2_API_KEY}")'
    if leak in s2src:
        s2.write_text(
            s2src.replace(leak, 'print(f"S2 API key set: {bool(S2_API_KEY)}")')
        )

    here = pathlib.Path(__file__).resolve().parent
    shutil.copy(here / "claude_backend.py", root / "utils" / "claude_backend.py")

    text = gem.read_text()
    assert text.count(MARK) == 2, "patch markers missing in gemini_utils.py"
    print(f"Patched {root}")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]).resolve())
