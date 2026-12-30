# Vídeo programático e renderização por código

Skill Criar Vídeos por Código: programa e renderiza vídeos MP4, overlays transparentes (ProRes 4444/WebM alpha) e peças visuais por código (HTML/CSS/JS/GSAP/HyperFrames + FFmpeg, áudio-primeiro TTS/multi-voz/SFX, legendas ASS, Blender Python bpy/MCP, Three.js 3D, ManimCE, estilo Vox/mapas animados, Remotion e OG images/thumbnails via Satori/Playwright/sharp), com execução adaptativa em etapas, decisões, gates e loops e linter determinístico.

**Compactação e otimização de contexto:** esta skill usa carregamento progressivo sob demanda, mantendo o `SKILL.md` enxuto e abrindo referências apenas quando necessário, sem encher a janela de contexto.

## Novidades do fluxo atual

- **Execução adaptativa em 3 níveis (Agent Loop):** **Nível 1** (OG/thumb, overlay mudo `<= 10s`, ajuste FFmpeg/ASS, teto de **2 rodadas**); **Nível 2** (multi-cena, áudio-primeiro, Dark/Vox, alpha) e **Nível 3** (3D Blender/Three.js, ManimCE ou `> 30s`), ambos com **5 etapas reais**, gate binário (`PASS`/`CORRIGIR`), loop cirúrgico de até **3 rodadas** por etapa e saída limpa `REVISAR` / `TETO_ATINGIDO`.
- **Predefinições de duração `30s` e `60s` + Gate de Duração Real vs. Alvo:** quando o usuário não informar duração, o contrato da Etapa 1 adota **`30s` ou `60s` (1 min)** conforme a densidade do conteúdo. Na Etapa 2, o `.wav` real medido no `ffprobe` precisa ficar dentro de `±10%` (ou `±2s`) de `target_duration` antes de animar e renderizar.
- **Fallback de captura via CDP direto sem Playwright:** quando `chromium` está instalado sem `playwright`, a captura determinística pode rodar via CDP direto (`Page.setDocumentContent`, `Runtime.evaluate` em `window.__seekFrame` e `Page.captureScreenshot` via `image2pipe` para o FFmpeg), inclusive em ambientes sandbox onde `127.0.0.1` é bloqueado.
- **Linter determinístico (`scripts/video_lint.py`):** valida regras de determinismo, contrato de busca por quadro e armadilhas de captura headless antes do render.

## Estrutura da skill

Total: 16 arquivos.

- `SKILL.md`
- `LICENSE`
- `NOTICE`
- `README.md`
- `.gitignore`
- `references/pipeline-video-programatico-ffmpeg.md`
- `references/estilo-vox-mapas-e-engenharia-reversa.md`
- `references/video-3d-blender-python-mcp.md`
- `references/audio-tts-e-legendas-ass.md`
- `references/gramatica-de-camera-e-storyboard.md`
- `references/video-3d-threejs-e-shaders.md`
- `references/videos-matematicos-manim.md`
- `references/imagens-programaticas-por-codigo.md`
- `references/migracao-remotion-e-licenca.md`
- `references/renderizacao-mcp-remota.md`
- `scripts/video_lint.py`

## Licença

Esta skill utiliza a licença **Apache-2.0** (com atribuições de terceiros e modificações por Tiagoworks). Consulte `LICENSE` e `NOTICE`.
