---
name: video-code
description: "Skill Criar Vídeos por Código: programa e renderiza vídeos MP4, overlays transparentes (ProRes 4444/WebM alpha) e peças visuais por código (HTML/CSS/JS/GSAP/HyperFrames + FFmpeg, áudio-primeiro TTS/multi-voz/SFX, legendas ASS, Blender Python bpy/MCP, Three.js 3D, ManimCE, estilo Vox/mapas animados, Remotion e OG images/thumbnails via Satori/Playwright/sharp), com execução adaptativa em etapas, decisões, gates e loops e linter determinístico. Acione para gerar ou renderizar vídeos por código, animações SVG/GSAP, overlays com canal alfa, cenas 3D em Blender/Three.js, vídeos dark/faceless ou estilo Vox programáticos, migrar Remotion ou criar thumbnails/cards por código. Não use para roteiros de vídeo curto (roteiro-curto), prompts de geradores de vídeo IA (video-prompts), design gráfico estático (design-grafico) nem diagramas SVG estáticos (diagrama-svg)."
---

# Vídeo programático e renderização por código

Produza e renderize vídeos MP4, overlays com fundo transparente e imagens estáticas **via código** com tempo determinístico em HTML/CSS/JS/GSAP + Chrome headless + FFmpeg, Blender Python (`bpy`) + MCP, Three.js offline, ManimCE e Satori/Playwright/sharp.

## Execução Agêntica Adaptativa (Níveis, Etapas e Loops)

Classifique o pedido pelo porte antes de codar (execução one-shot: adote defaults coerentes como `30s` ou `60s`, `1080x1920` ou `1920x1080`, `30 fps` quando omitidos, pausando **somente** para confirmar instalação de dependências pesadas ou MCP remoto):

### Níveis de Execução por Input
- **Nível 1 (Direto, teto de 2 rodadas):** 1 OG image/thumbnail via Satori/Playwright, 1 overlay transparente mudo `<= 10s`, ou ajuste pontual de comando FFmpeg/legenda `.ass`. Abra a referência da frente, execute em 1 passada e valide com `scripts/video_lint.py` (se HTML/JS), `ffprobe` (se vídeo) ou inspeção visual (se PNG/WebP). **Gate (`PASS`):** 0 erros bloqueantes e saída íntegra.
- **Nível 2 (Multi-cena 2D/Áudio-primeiro/Dark/Vox/Alpha, teto de 3 rodadas por etapa):** execute as **5 etapas reais** abaixo com gate binário (`PASS` / `CORRIGIR`) e loop cirúrgico apenas na etapa reprovada.
- **Nível 3 (3D Blender/Three.js, ManimCE ou vídeo `> 30s`, teto de 3 rodadas por etapa):** execute as **5 etapas reais** abaixo reforçando QA visual em múltiplos quadros-chave/chunks retomáveis e conferência estrita de duração e memória/GPU antes do render final.

### As 5 Etapas Reais (Decisão -> Execução -> Gate -> Loop)

1. **Etapa 1: Ambiente, Decisão de Motor e Contrato**
   - **Ação:** cheque binários locais (`ffmpeg`, `ffprobe`, Playwright/Chromium, `blender`, `manim`, `latex`). Confirme antes de instalar dependências pesadas ou acionar MCP remoto.
   - **Decisão de motor:**
     - Motion 2D/2.5D, UI, SVG, Dark/Vox, mapas, overlays transparentes -> **HTML/CSS/JS/GSAP + Chrome headless + FFmpeg** (`references/pipeline-video-programatico-ffmpeg.md` + `references/estilo-vox-mapas-e-engenharia-reversa.md`).
     - 3D cinematográfico, Geometry Nodes, malhas GLB/IA -> **Blender Python `bpy` / MCP** (`references/video-3d-blender-python-mcp.md`).
     - Shaders GLSL ou 3D WebGL leve -> **Three.js offline** (`references/video-3d-threejs-e-shaders.md`).
     - Provas matemáticas, gráficos e algoritmos didáticos -> **ManimCE** (`references/videos-matematicos-manim.md`).
     - Thumbnails, OG images, cards em lote -> **Satori/Playwright/sharp** (`references/imagens-programaticas-por-codigo.md`).
   - **Contrato:** trave resolução (`1920x1080`, `1080x1920` ou `1080x1080`), `fps` (`30` ou `60`), safe zones, duração alvo (`target_duration`: preferencialmente **`30s` ou `60s`** se omitida) e `window.__VIDEO_META__`.
   - **Gate 1 (`PASS`/`CORRIGIR`):** binários confirmados e contrato fechado (ou limitação/fallback declarados).

2. **Etapa 2: Áudio-Primeiro, Multi-Vozes e Mapa de SFX (pular se vídeo mudo)**
   - **Ação:** carregue `references/audio-tts-e-legendas-ass.md`. Gere ou receba narração nivelada, meça durações reais com `ffprobe`, extraia timestamps palavra a palavra (`faster-whisper`/WhisperX) e mapeie SFX locais aos timestamps exatos.
   - **Gate 2 (`PASS`/`CORRIGIR`):** todas as cenas ancoradas em durações reais de áudio e `audio_duration` dentro de `±10%` (ou `±2s`) de `target_duration`. Fora da faixa, faça loop ajustando texto/pausas/ritmo e regenerando o áudio antes de animar.

3. **Etapa 3: Composição Determinística e Lint (`video_lint.py`)**
   - **Ação:** codifique com relógio explícito (`t = frame / fps`, zero `setTimeout`/`setInterval`/`Date.now()`/`Math.random()` sem seed/`repeat: -1`). Quando o insumo vier de `roteiro-curto`, traduza `[CENA CITADA]`, `[SVG/MOTION]`, `[BLENDER 3D]`, `[POP-UP/MSG]` e `[SFX]` conforme `references/estilo-vox-mapas-e-engenharia-reversa.md`.
   - **Validação automática:** em composições HTML/CSS/JS, rode `python3 scripts/video_lint.py <arquivo_ou_pasta> --strict`.
   - **Gate 3 (`PASS`/`CORRIGIR`):** `0` erros bloqueantes e `0` warnings sob `--strict` no `video_lint.py` (ou rode sem `--strict` se warnings forem apenas informativos) e fontes/ativos locais carregados.

4. **Etapa 4: Loop de QA Visual em Rascunho (Nunca renderizar às cegas)**
   - **Ação:** gere evidência visual leve antes do render final em 1080p: **contact sheet** dos quadros-chave (início/meio/fim de cada cena + `±0.1s` de cada corte) + rascunho leve (`640x360` ou `540x960` a `15 fps` em HTML/Three.js; viewport/EEVEE em Blender; `manim -ql -s` e `-ql` em ManimCE).
   - **Gate 4 (`PASS`/`CORRIGIR`):** alinhamento, contraste, safe zones `9:16`, zero texto cortado/sobreposto, zero cena congelada e sincronia áudio-visual aprovados. Se falhar, volte cirurgicamente à Etapa 3 só na cena defeituosa.

5. **Etapa 5: Render Final, Mixagem e Auditoria `ffprobe`**
   - **Ação:** exporte no destino exato (MP4 H.264 BT.709 `yuv420p` `+faststart`, MOV ProRes 4444, WebM VP9 alpha, GIF otimizado ou OpenTimelineIO) com `sidechaincompress` + `loudnorm=I=-14:TP=-1.5:LRA=11`.
   - **Gate 5 (`PASS`/`CORRIGIR`):** `ffprobe` confirma `width`, `height`, `r_frame_rate`, `pix_fmt`, `color_space`, `duration` e áudio batendo 100% com `window.__VIDEO_META__`. Se divergir, corrija a linha FFmpeg e revalide.

## Mapa de Roteamento Progressivo

Carregue apenas os arquivos exigidos pela etapa e motor atuais, sem teto fixo quando o projeto combinar frentes:

| Arquivo | Quando abrir | O que você encontra lá dentro |
| :--- | :--- | :--- |
| `references/pipeline-video-programatico-ffmpeg.md` | Montar composição HTML/CSS/JS/GSAP, captura Playwright, FFmpeg (MP4, ProRes 4444, WebM alpha, GIF, OpenTimelineIO) ou validação `ffprobe`. | Regras de determinismo (base HyperFrames Apache-2.0), CSS SVG draw-on, safe zones `9:16`, captura double-rAF, `image2pipe`, `tmix`, overlays transparentes, GIF, `loudnorm` e `ffprobe`. |
| `references/estilo-vox-mapas-e-engenharia-reversa.md` | Codar vídeos Dark/Faceless, estilo Vox, mapas animados, print-para-motion, analisar vídeo referência longo ou integrar com `roteiro-curto`. | Ponte direta de `[CENA CITADA]`/`[SVG/MOTION]`/`[BLENDER 3D]`/`[POP-UP/MSG]`/`[SFX]`, blocos reutilizáveis (pop-ups, recortes, contadores), mapas MapLibre/CesiumJS, Print para Motion e amostra de 3 min para clonar ritmo. |
| `references/video-3d-blender-python-mcp.md` | Criar ou automatizar animações 3D reais em Blender via Python (`bpy`) ou Blender MCP. | Setup Blender headless e Blender MCP (5.1+ / `dcc-mcp-blender`), cena determinística em `bpy`, Geometry Nodes, importação GLB/Polyhaven/malhas IA, QA por screenshot da viewport e render em chunks. |
| `references/audio-tts-e-legendas-ass.md` | Trabalhar com narração TTS (1 ou múltiplas vozes), pasta local de SFX, alinhamento palavra a palavra, legendas ASS ou auto-ducking. | Fluxo áudio-primeiro, multi-vozes niveladas, disparo de pasta de SFX por keyframe (`adelay` + `amix`), `faster-whisper`/WhisperX, karaokê ASS (`\kf`), `sidechaincompress` e J/L-cuts. |
| `references/gramatica-de-camera-e-storyboard.md` | Planejar paralaxe 2.5D, tempo mínimo de leitura, sincronia por BPM, morph de produto ou shot list em quadros. | Fatores `0.3x`/`1.0x`/`1.4x`, fórmula de permanência de texto, grade rítmica por BPM, morph contínuo e modelo de shot list em quadros. |
| `references/video-3d-threejs-e-shaders.md` | Renderizar cenas 3D WebGL2/WebGPU e shaders GLSL offline para MP4 em Three.js. | Determinismo com `u_time = frame / fps`, APIs Three.js r186+ (`HDRLoader`, `AgXToneMapping`), setup headless com `preserveDrawingBuffer` e chunks retomáveis. |
| `references/videos-matematicos-manim.md` | Criar animações matemáticas, provas visuais, gráficos dinâmicos ou algoritmos didáticos em Python. | Separação ManimCE vs. ManimGL, pré-checagem `manim`/`latex`, anti-sobreposição com `VGroup`, fluxo áudio-primeiro e CLI em 2 estágios (`-ql` -> `-qh`). |
| `references/imagens-programaticas-por-codigo.md` | Gerar PNG/WebP estáticos por código (OG images, thumbnails YouTube, cards sociais ou lotes com `sharp`). | Dimensões padrão, árvore de 4 motores (Satori, Playwright, híbrido IA + código, `sharp`), regras de fonte/contraste e checklist visual. |
| `references/migracao-remotion-e-licenca.md` | Quando o usuário citar Remotion, Agent Skills do Remotion ou precisar migrar React/Remotion para HTML/GSAP/HyperFrames. | Esclarecimento da licença Remotion (> 3 pessoas), comparativo com HyperFrames Apache-2.0, mapa de migração (`<Sequence>`, `inputProps`, áudio) e `amix`. |
| `references/renderizacao-mcp-remota.md` | Quando o usuário confirmar delegar render pesado para servidor MCP remoto (ex.: HyperFrames cloud/Lambda). | Isolamento de credenciais, consentimento de escopos, fallback local obrigatório e validação pós-render com `ffprobe`. |
| `scripts/video_lint.py` | Antes de renderizar qualquer composição HTML/CSS/JS/TS de vídeo programático (Etapa 3). | Linter Python 3 stdlib (`--json`, `--strict`): barra `setTimeout`/`setInterval`, `Date.now()`, `Math.random()` sem seed, `repeat: -1`, `fetch()`, `autoAlpha` em `.clip` raiz, WebGL sem `preserveDrawingBuffer` e ausência de `window.__seekFrame`. |

## Regras transversais, One-Shot e Fronteiras

1. **Autonomia controlada:** pause o one-shot **apenas** antes de instalar dependências pesadas (Chromium, Blender, LaTeX, Manim, FFmpeg) ou acionar render remoto via MCP; todo o resto segue direto com defaults coerentes.
2. **Entrega comprovada e saída limpa:** informe o arquivo final com o resumo literal do `ffprobe` (ou declare explicitamente a limitação do ambiente). Se atingir o teto de rodadas (`2` no Nível 1; `3` por etapa nos Níveis 2 e 3) com erro bloqueante ou divergência de `ffprobe`, interrompa o loop e entregue marcado como `REVISAR` / `TETO_ATINGIDO` listando a etapa e o erro exato.
3. **Fronteiras de escopo:** roteiros verticais 9:16 e decupagem -> `roteiro-curto`; prompts cinematográficos para geradores de vídeo IA -> `video-prompts`; design gráfico estático/identidade -> `design-grafico`; diagramas SVG estáticos -> `diagrama-svg`.
4. **Bloco final obrigatório (dúvidas e premissas):** ao final da entrega one-shot, inclua sempre um bloco curto **Dúvidas e premissas assumidas** listando parâmetros assumidos (resolução, FPS, duração, motor, voz/SFX ou fontes), limitações de ambiente e perguntas objetivas para ajuste futuro (se não houver pendências, informe em 1 linha).
