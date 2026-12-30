#!/usr/bin/env python3
"""Linter deterministico para composicoes de video programatico (HTML/CSS/JS/TS).

Valida regras de determinismo, contrato de busca por quadro e armadilhas
comuns de renderizacao headless antes de gastar tempo no FFmpeg.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from video_lint_scanners import (
    FETCH_RE,
    FONT_CDN_RE,
    GSAP_CALL_RE,
    GSAP_USE_RE,
    HTML_EXTS,
    JS_EXTS,
    LAG_SMOOTHING_RE,
    MATH_RANDOM_RE,
    NON_JS_SCRIPT_TYPES,
    PRESERVE_FALSE_RE,
    PRESERVE_TRUE_RE,
    REPEAT_INF_QUOTED_RE,
    REPEAT_INF_RE,
    ROOT_CLIP_PROP_RE,
    SCRIPT_SRC_RE,
    SCRIPT_TYPE_RE,
    SEEK_FRAME_DEF_BRACKET_RE,
    SEEK_FRAME_DEF_CODE_RE,
    TAG_SCRIPT_RE,
    TAG_STYLE_RE,
    THREE_CLOCK_RE,
    TIMER_RE,
    VALID_EXTS,
    VIDEO_META_BRACKET_RE,
    VIDEO_META_CODE_RE,
    VIRTUAL_CLOCK_RE,
    WALL_CLOCK_RE,
    WEBGL_CONTEXT_RE,
    _extract_html_parts,
    _mask_non_newlines,
    collect_files,
    extract_balanced_parens,
    line_number,
    scan_css,
    scan_js,
    strip_html_comments,
)

def lint_project(files: list[Path], strict: bool = False) -> dict:
    errors: list[dict] = []
    warnings: list[dict] = []

    has_seek_frame = False
    has_video_meta = False
    has_gsap = False
    has_lag_smoothing = False
    has_virtual_clock = False
    has_html_or_js = False

    parsed_files: list[tuple[Path, str, str, list[tuple[int, str, str]]]] = []

    for path in files:
        ext = path.suffix.lower()
        try:
            raw = path.read_text(encoding="utf-8-sig", errors="replace")
        except OSError as exc:
            errors.append(
                {
                    "code": "FILE_READ_ERROR",
                    "file": str(path),
                    "line": 0,
                    "message": f"Falha ao ler arquivo: {exc}",
                }
            )
            continue

        if ext in HTML_EXTS:
            has_html_or_js = True
            html_clean, script_blocks, has_gsap_src = _extract_html_parts(raw)
            if has_gsap_src:
                has_gsap = True
            parsed_files.append((path, ext, html_clean, script_blocks))
        elif ext in JS_EXTS:
            has_html_or_js = True
            nc, code = scan_js(raw)
            parsed_files.append((path, ext, nc, [(0, nc, code)]))
        else:
            css_clean = scan_css(raw)
            parsed_files.append((path, ext, css_clean, []))

        for _, nc, code in parsed_files[-1][3]:
            if SEEK_FRAME_DEF_CODE_RE.search(code) or SEEK_FRAME_DEF_BRACKET_RE.search(nc):
                has_seek_frame = True
            if VIDEO_META_CODE_RE.search(code) or VIDEO_META_BRACKET_RE.search(nc):
                has_video_meta = True
            if GSAP_USE_RE.search(code):
                has_gsap = True
            if LAG_SMOOTHING_RE.search(code):
                has_lag_smoothing = True
            if VIRTUAL_CLOCK_RE.search(code):
                has_virtual_clock = True

    for path, ext, full_nc, script_blocks in parsed_files:
        rel = str(path)

        # Regras de JS/TS (arquivos JS/TS ou blocos <script> em HTML)
        for base_offset, nc, code in script_blocks:
            # 1. setTimeout / setInterval
            for m in TIMER_RE.finditer(code):
                errors.append(
                    {
                        "code": "NON_DETERMINISTIC_TIMER",
                        "file": rel,
                        "line": line_number(full_nc, base_offset + m.start()),
                        "message": f"Uso de `{m.group(1)}()` quebra o determinismo quadro a quadro. Use timeline GSAP controlada por `t = frame / fps`.",
                    }
                )

            # 2. Date.now() / performance.now() sem shim virtual
            for m in WALL_CLOCK_RE.finditer(code):
                if m.group(1) == "performance.now" and has_virtual_clock:
                    continue
                errors.append(
                    {
                        "code": "WALL_CLOCK_DEPENDENCY",
                        "file": rel,
                        "line": line_number(full_nc, base_offset + m.start()),
                        "message": f"Uso de `{m.group(1)}()` depende do relogio real do sistema. Calcule tempo a partir de `frame / fps`.",
                    }
                )

            # 3. Math.random()
            for m in MATH_RANDOM_RE.finditer(code):
                errors.append(
                    {
                        "code": "UNSEEDED_RANDOM",
                        "file": rel,
                        "line": line_number(full_nc, base_offset + m.start()),
                        "message": "`Math.random()` gera quadros inconsistentes entre execucoes. Use PRNG com seed fixa (ex.: Mulberry32).",
                    }
                )

            # 4. repeat: -1 no GSAP (unquoted e quoted key)
            repeat_lines: set[int] = set()
            for m in REPEAT_INF_RE.finditer(code):
                ln = line_number(full_nc, base_offset + m.start())
                repeat_lines.add(ln)
                errors.append(
                    {
                        "code": "INFINITE_GSAP_REPEAT",
                        "file": rel,
                        "line": ln,
                        "message": "`repeat: -1` cria loop infinito no GSAP e pode travar seeks/duracao. Defina contagem finita compativel com a duracao.",
                    }
                )
            for m in REPEAT_INF_QUOTED_RE.finditer(nc):
                # Evita falso positivo se a chave "repeat" estiver dentro de outra string
                quote_idx = m.start()
                while quote_idx < m.end() and nc[quote_idx] not in ("'", '"'):
                    quote_idx += 1
                if quote_idx < len(code) and code[quote_idx] in ("'", '"'):
                    ln = line_number(full_nc, base_offset + quote_idx)
                    if ln not in repeat_lines:
                        errors.append(
                            {
                                "code": "INFINITE_GSAP_REPEAT",
                                "file": rel,
                                "line": ln,
                                "message": "`repeat: -1` cria loop infinito no GSAP e pode travar seeks/duracao. Defina contagem finita compativel com a duracao.",
                            }
                        )

            # 5. fetch() durante render
            for m in FETCH_RE.finditer(code):
                errors.append(
                    {
                        "code": "NETWORK_FETCH_IN_RENDER",
                        "file": rel,
                        "line": line_number(full_nc, base_offset + m.start()),
                        "message": "`fetch()` durante a captura torna o render dependente de rede. Embuta dados ou carregue ativos locais antes do quadro 0.",
                    }
                )

            # 6. autoAlpha/display/visibility no container .clip raiz
            for m in GSAP_CALL_RE.finditer(nc):
                open_idx = nc.find("(", m.start())
                if open_idx == -1:
                    continue
                close_idx = extract_balanced_parens(code, open_idx)
                args_code = code[m.end() : close_idx]
                if ROOT_CLIP_PROP_RE.search(args_code):
                    errors.append(
                        {
                            "code": "ROOT_CLIP_VISIBILITY",
                            "file": rel,
                            "line": line_number(full_nc, base_offset + m.start()),
                            "message": "Nao anime `autoAlpha`/`display`/`visibility` no container `.clip` raiz; anime no filho interno (ex.: `.clip > .cena-conteudo`).",
                        }
                    )

            # 7. WebGL sem preserveDrawingBuffer: true
            for m in WEBGL_CONTEXT_RE.finditer(nc):
                open_idx = nc.find("(", m.start())
                if open_idx == -1:
                    continue
                close_idx = extract_balanced_parens(code, open_idx)
                opts_code = code[m.end() : close_idx]
                if PRESERVE_FALSE_RE.search(opts_code):
                    warnings.append(
                        {
                            "code": "WEBGL_PRESERVE_BUFFER_FALSE",
                            "file": rel,
                            "line": line_number(full_nc, base_offset + m.start()),
                            "message": "Contexto WebGL com `preserveDrawingBuffer: false` pode gerar tela preta em screenshots headless. Defina `true`.",
                        }
                    )
                elif not PRESERVE_TRUE_RE.search(opts_code):
                    warnings.append(
                        {
                            "code": "WEBGL_NO_PRESERVE_BUFFER",
                            "file": rel,
                            "line": line_number(full_nc, base_offset + m.start()),
                            "message": "Contexto WebGL sem `preserveDrawingBuffer: true` pode gerar tela preta em screenshots headless.",
                        }
                    )

            # 8. THREE.Clock()
            for m in THREE_CLOCK_RE.finditer(code):
                errors.append(
                    {
                        "code": "THREE_REAL_CLOCK",
                        "file": rel,
                        "line": line_number(full_nc, base_offset + m.start()),
                        "message": "`THREE.Clock()` usa tempo real. Passe `u_time = frame / fps` diretamente no render sincrono.",
                    }
                )

        # 9. Fontes externas via CDN em HTML/CSS/JS
        for m in FONT_CDN_RE.finditer(full_nc):
            warnings.append(
                {
                    "code": "EXTERNAL_FONT_CDN",
                    "file": rel,
                    "line": line_number(full_nc, m.start()),
                    "message": "Fonte carregada via CDN externa. Prefira `@font-face` apontando para `.woff2` local para determinismo offline.",
                }
            )

    # Checagens de nivel de projeto
    if has_html_or_js:
        if not has_seek_frame:
            errors.append(
                {
                    "code": "MISSING_SEEK_FRAME",
                    "file": str(files[0]) if files else "",
                    "line": 0,
                    "message": "Contrato `window.__seekFrame(frame, fps)` nao encontrado no projeto.",
                }
            )
        if not has_video_meta:
            warnings.append(
                {
                    "code": "MISSING_VIDEO_META",
                    "file": str(files[0]) if files else "",
                    "line": 0,
                    "message": "Metadados `window.__VIDEO_META__` (width, height, fps, durationInSeconds) nao encontrados.",
                }
            )
        if has_gsap and not has_lag_smoothing:
            warnings.append(
                {
                    "code": "MISSING_LAG_SMOOTHING",
                    "file": str(files[0]) if files else "",
                    "line": 0,
                    "message": "GSAP detectado sem `gsap.ticker.lagSmoothing(0)`. Zere o lagSmoothing para impedir saltos temporais.",
                }
            )

    status = "PASS" if (not errors and not (strict and warnings)) else "CORRIGIR"
    return {
        "status": status,
        "files_checked": len(files),
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
    }


def _emit_fatal(message: str, use_json: bool) -> int:
    if use_json:
        payload = {
            "status": "ERRO",
            "error": message,
            "files_checked": 0,
            "error_count": 0,
            "warning_count": 0,
            "errors": [],
            "warnings": [],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"Erro: {message}", file=sys.stderr)
    return 2


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Valida determinismo e contrato de render de composicoes de video por codigo."
    )
    parser.add_argument("target", help="Arquivo ou diretorio da composicao (HTML/CSS/JS/TS)")
    parser.add_argument("--json", action="store_true", help="Emite relatorio estruturado em JSON")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Retorna codigo de saida 1 tambem quando houver warnings",
    )
    args = parser.parse_args()

    target = Path(args.target)
    try:
        exists = target.exists()
    except OSError as exc:
        return _emit_fatal(f"falha ao acessar caminho: {target} ({exc})", args.json)

    if not exists:
        return _emit_fatal(f"caminho nao encontrado: {target}", args.json)

    try:
        files = collect_files(target)
    except OSError as exc:
        return _emit_fatal(f"falha ao listar arquivos em: {target} ({exc})", args.json)

    if not files:
        if target.is_file():
            return _emit_fatal(
                f"extensao nao suportada (use HTML/CSS/JS/TS): {target}", args.json
            )
        return _emit_fatal(
            f"nenhum arquivo HTML/CSS/JS/TS encontrado em: {target}", args.json
        )

    result = lint_project(files, strict=args.strict)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(
            f"Gate Etapa 3: {result['status']} | arquivos={result['files_checked']} | "
            f"erros={result['error_count']} | warnings={result['warning_count']}"
        )
        for item in result["errors"]:
            loc = f"{item['file']}:{item['line']}" if item["line"] else item["file"]
            print(f"[ERRO] {item['code']} ({loc}): {item['message']}")
        for item in result["warnings"]:
            loc = f"{item['file']}:{item['line']}" if item["line"] else item["file"]
            print(f"[AVISO] {item['code']} ({loc}): {item['message']}")

    if result["error_count"] > 0:
        return 1
    if args.strict and result["warning_count"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
