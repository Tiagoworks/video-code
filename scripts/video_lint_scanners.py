"""Regexes, scanners JS/CSS e parsers HTML auxiliares para video_lint.py."""
from __future__ import annotations
import re
from pathlib import Path

VALID_EXTS = {".html", ".htm", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".css"}
JS_EXTS = {".js", ".mjs", ".cjs", ".ts", ".tsx"}
HTML_EXTS = {".html", ".htm"}
NON_JS_SCRIPT_TYPES = {
    "application/json",
    "application/ld+json",
    "importmap",
    "speculationrules",
    "text/plain",
}

TAG_SCRIPT_RE = re.compile(r"<script\b([^>]*)>(.*?)</script\s*>", re.IGNORECASE | re.DOTALL)
TAG_STYLE_RE = re.compile(r"<style\b[^>]*>(.*?)</style\s*>", re.IGNORECASE | re.DOTALL)
SCRIPT_SRC_RE = re.compile(r"""\bsrc\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""", re.IGNORECASE)
SCRIPT_TYPE_RE = re.compile(r"""\btype\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""", re.IGNORECASE)

TIMER_RE = re.compile(
    r"(?<![.\w$])(?:(?:window|globalThis|self)\s*\.\s*)?(setTimeout|setInterval)\s*\("
)
WALL_CLOCK_RE = re.compile(
    r"(?<![.\w$])(?:(?:window|globalThis|self)\s*\.\s*)?(Date\.now|performance\.now)\s*\("
)
MATH_RANDOM_RE = re.compile(
    r"(?<![.\w$])(?:(?:window|globalThis|self)\s*\.\s*)?Math\.random\s*\("
)
REPEAT_INF_RE = re.compile(r"\brepeat\s*:\s*-\s*1(?!\d|\.\d)")
REPEAT_INF_QUOTED_RE = re.compile(r"""(?:[{,]|^)\s*['"]repeat['"]\s*:\s*-\s*1(?!\d|\.\d)""", re.MULTILINE)
FETCH_RE = re.compile(
    r"(?<!function\s)(?<![.\w$])(?:(?:window|globalThis|self)\s*\.\s*)?fetch\s*\("
)
GSAP_CALL_RE = re.compile(
    r"""\bgsap\s*\.\s*(?:set|to|from|fromTo)\s*\(\s*(['"`])\.clip\1\s*,""",
)
ROOT_CLIP_PROP_RE = re.compile(r"\b(?:autoAlpha|display|visibility)\s*:")
WEBGL_CONTEXT_RE = re.compile(
    r"""\bgetContext\s*\(\s*(['"`])webgl2?\1\s*(?:,)?""",
)
PRESERVE_TRUE_RE = re.compile(r"\bpreserveDrawingBuffer\s*:\s*(?:true|!0)\b")
PRESERVE_FALSE_RE = re.compile(r"\bpreserveDrawingBuffer\s*:\s*(?:false|!1|0)\b")
THREE_CLOCK_RE = re.compile(r"\bnew\s+THREE\.Clock\s*\(")
FONT_CDN_RE = re.compile(r"https?://fonts\.(?:googleapis|gstatic)\.com")
SEEK_FRAME_DEF_CODE_RE = re.compile(
    r"\b(?:(?:window|globalThis|self)\s*\.\s*)?__seekFrame\s*=|\bfunction\s+__seekFrame\b"
)
SEEK_FRAME_DEF_BRACKET_RE = re.compile(
    r"""\b(?:window|globalThis|self)\s*\[\s*['"]__seekFrame['"]\s*\]\s*="""
)
VIDEO_META_CODE_RE = re.compile(r"\b__VIDEO_META__\b")
VIDEO_META_BRACKET_RE = re.compile(
    r"""\b(?:window|globalThis|self)\s*\[\s*['"]__VIDEO_META__['"]\s*\]"""
)
GSAP_USE_RE = re.compile(r"\bgsap\b")
LAG_SMOOTHING_RE = re.compile(r"\blagSmoothing\s*\(\s*0\s*(?:,|\))")
VIRTUAL_CLOCK_RE = re.compile(r"\b__nativeRAF\b")


def _mask_non_newlines(text: str) -> str:
    return "".join("\n" if ch == "\n" else " " for ch in text)


def scan_js(text: str) -> tuple[str, str]:
    """Retorna (no_comments, code_only) preservando indices e quebras de linha."""
    n = len(text)
    no_comments = list(text)
    code_only = list(text)
    i = 0
    # Stack de profundidade de chaves para expressoes ${...} em template literals
    template_brace_stack: list[int] = []
    in_template_expr = False

    def blank(idx: int, clear_code: bool = True, clear_nc: bool = False) -> None:
        if text[idx] == "\n":
            return
        if clear_nc:
            no_comments[idx] = " "
        if clear_code:
            code_only[idx] = " "

    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""

        # Comentario de linha //
        if ch == "/" and nxt == "/":
            while i < n and text[i] != "\n":
                blank(i, clear_code=True, clear_nc=True)
                i += 1
            continue

        # Comentario de bloco /* ... */
        if ch == "/" and nxt == "*":
            blank(i, clear_code=True, clear_nc=True)
            blank(i + 1, clear_code=True, clear_nc=True)
            i += 2
            while i < n:
                if text[i] == "*" and i + 1 < n and text[i + 1] == "/":
                    blank(i, clear_code=True, clear_nc=True)
                    blank(i + 1, clear_code=True, clear_nc=True)
                    i += 2
                    break
                blank(i, clear_code=True, clear_nc=True)
                i += 1
            continue

        # String simples '...' ou dupla "..."
        if ch in ("'", '"'):
            quote = ch
            i += 1
            while i < n:
                if text[i] == "\\" and i + 1 < n:
                    blank(i, clear_code=True, clear_nc=False)
                    blank(i + 1, clear_code=True, clear_nc=False)
                    i += 2
                    continue
                if text[i] == quote:
                    i += 1
                    break
                blank(i, clear_code=True, clear_nc=False)
                i += 1
            continue

        # Fechamento de expressao ${...} dentro de template literal
        if ch == "{" and template_brace_stack:
            template_brace_stack[-1] += 1
            i += 1
            continue

        if ch == "}" and template_brace_stack:
            template_brace_stack[-1] -= 1
            if template_brace_stack[-1] == 0:
                template_brace_stack.pop()
                i += 1
                in_template_expr = False
                # Retoma corpo do template literal
                while i < n:
                    if text[i] == "\\" and i + 1 < n:
                        blank(i, clear_code=True, clear_nc=False)
                        blank(i + 1, clear_code=True, clear_nc=False)
                        i += 2
                        continue
                    if text[i] == "$" and i + 1 < n and text[i + 1] == "{":
                        blank(i, clear_code=True, clear_nc=False)
                        blank(i + 1, clear_code=True, clear_nc=False)
                        i += 2
                        template_brace_stack.append(1)
                        in_template_expr = True
                        break
                    if text[i] == "`":
                        i += 1
                        break
                    blank(i, clear_code=True, clear_nc=False)
                    i += 1
                continue
            i += 1
            continue

        # Inicio de template literal `...`
        if ch == "`" and not in_template_expr:
            i += 1
            while i < n:
                if text[i] == "\\" and i + 1 < n:
                    blank(i, clear_code=True, clear_nc=False)
                    blank(i + 1, clear_code=True, clear_nc=False)
                    i += 2
                    continue
                if text[i] == "$" and i + 1 < n and text[i + 1] == "{":
                    blank(i, clear_code=True, clear_nc=False)
                    blank(i + 1, clear_code=True, clear_nc=False)
                    i += 2
                    template_brace_stack.append(1)
                    in_template_expr = True
                    break
                if text[i] == "`":
                    i += 1
                    break
                blank(i, clear_code=True, clear_nc=False)
                i += 1
            continue

        i += 1

    return "".join(no_comments), "".join(code_only)


def scan_css(text: str) -> str:
    """Remove comentarios /* ... */ em CSS preservando strings e quebras de linha."""
    n = len(text)
    out = list(text)
    i = 0
    while i < n:
        ch = text[i]
        if ch in ("'", '"'):
            quote = ch
            i += 1
            while i < n:
                if text[i] == "\\" and i + 1 < n:
                    i += 2
                    continue
                if text[i] == quote:
                    i += 1
                    break
                i += 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "*":
            if text[i] != "\n":
                out[i] = " "
            if text[i + 1] != "\n":
                out[i + 1] = " "
            i += 2
            while i < n:
                if text[i] == "*" and i + 1 < n and text[i + 1] == "/":
                    out[i] = " "
                    out[i + 1] = " "
                    i += 2
                    break
                if text[i] != "\n":
                    out[i] = " "
                i += 1
            continue
        i += 1
    return "".join(out)


def strip_html_comments(text: str) -> str:
    """Remove comentarios <!-- ... --> preservando indices e quebras de linha."""
    def repl(match: re.Match[str]) -> str:
        return _mask_non_newlines(match.group(0))

    return re.sub(r"<!--.*?-->", repl, text, flags=re.DOTALL)


def extract_balanced_parens(text: str, open_paren_idx: int) -> int:
    """Dado o indice de '(', retorna o indice de ')' correspondente ou len(text)."""
    depth = 0
    i = open_paren_idx
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return n


def line_number(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def collect_files(target: Path) -> list[Path]:
    if target.is_file():
        if target.suffix.lower() in VALID_EXTS:
            return [target]
        return []
    if target.is_dir():
        files = [
            p
            for p in sorted(target.rglob("*"))
            if p.is_file()
            and p.suffix.lower() in VALID_EXTS
            and "node_modules" not in p.parts
            and ".git" not in p.parts
        ]
        return files
    return []


def _extract_html_parts(raw: str) -> tuple[str, list[tuple[int, str, str]], bool]:
    """Retorna (html_no_comments, script_blocks[(offset, no_comments, code_only)], has_gsap_src)."""
    html_clean = strip_html_comments(raw)
    has_gsap_src = False

    # Limpa comentarios CSS dentro de <style> sem alterar offsets
    style_parts = list(html_clean)
    for m in TAG_STYLE_RE.finditer(html_clean):
        s, e = m.start(1), m.end(1)
        style_parts[s:e] = list(scan_css(html_clean[s:e]))
    html_clean = "".join(style_parts)

    script_blocks: list[tuple[int, str, str]] = []
    for m in TAG_SCRIPT_RE.finditer(html_clean):
        attrs = m.group(1) or ""
        type_match = SCRIPT_TYPE_RE.search(attrs)
        if type_match:
            stype = (type_match.group(1) or type_match.group(2) or type_match.group(3) or "").strip().lower()
            if stype in NON_JS_SCRIPT_TYPES:
                continue

        src_match = SCRIPT_SRC_RE.search(attrs)
        if src_match:
            src_val = (src_match.group(1) or src_match.group(2) or src_match.group(3) or "").lower()
            if "gsap" in src_val:
                has_gsap_src = True

        body = m.group(2)
        if body:
            nc, code = scan_js(body)
            script_blocks.append((m.start(2), nc, code))

    return html_clean, script_blocks, has_gsap_src
