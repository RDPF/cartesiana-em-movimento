# Resposta à auditoria da v2.2.0 — v2.2.1

Este documento mapeia os achados reproduzidos na v2.2.0 para as mudanças da v2.2.1.

| Achado | Estado v2.2.1 | Implementação / teste |
|---|---|---|
| Alto contraste incompleto | Corrigido | Paleta única em `core/theme.py`; plugins sem hex fixo; todos os `create_text` têm `fill`; ttk tematizado. |
| Robô não opera só por Gestos/Teclado | Corrigido | Setas montam + Enter executa; gesto confirma passos e punho sobre posição planejada executa. Testes Tk para ambos. |
| Controle Aéreo revela destino | Corrigido | Enunciado fornece posição + deslocamento e pede a nova posição. Teste garante que `target` não aparece no prompt. |
| Confirmação fantasma residual | Corrigido | `feed_observation()` zera `_confirm` ao perder o ponteiro antes do consumo. Regressão dedicada. |
| Modo interno prende foco / pula lifecycle | Corrigido | Caminho e Reta chamam `UIBridge.new_round()` → reset + log + foco seguro. |
| Restart de câmera após join timeout | Corrigido no lifecycle | `_restart_pending`; nova thread só após `release`; thread antiga só limpa sua própria referência. Teste com captura lenta simulada. |
| Escala só após restart | Corrigido | `ThemeManager` com fontes nomeadas + fator geométrico; atualização imediata. |
| Resumo perde rodadas | Corrigido | agrupamento por `(session_id, round)`; `session_id` incluído nos eventos. |
| Som pouco informativo | Melhorado | tons distintos por `winsound.Beep` no Windows; fallback Tk fora do Windows. |
| Dependências OpenCV concorrentes | Mitigado | removido `opencv-python` explícito; MediaPipe instala a variante necessária. |
| `after_idle` em canvas destruído | Corrigido | job de foco cancelável e callback valida plugin corrente. |
| Snapshot copia frame repetido | Corrigido | `snapshot(since_version)` evita cópia quando a versão não mudou. |
| Corrida altera prompt diretamente | Corrigido | `RoundManager.update_prompt()`. |
| Estilo antigo em layout/plugin/scoring | Corrigido | módulos reformatados e fonte específica de Windows removida. |
| Tesouro usa distância euclidiana decimal | Corrigido | distância Manhattan em passos + pistas direcionais. |
| Batalha 7º ano excessivamente grande | Corrigido | zona efetiva `−5..5` + frota maior. |
| BNCC EF07MA03 em atividades 2-D | Corrigido | EF07MA03 reservado à Reta; atividades de coordenadas usam EF06MA16 como retomada quando aplicável. |
| Webcam/MediaPipe real não validado | **Pendente por hardware** | Script `tools/camera_acceptance.py` + protocolo `ACCEPTANCE_WINDOWS.md`. |

## Gate automatizado

- headless: **39 passed, 5 skipped**;
- Xvfb: **57 passed**;
- compileall: **OK**.

A v2.2.1 deve ser tratada como **release candidate de sala** até o teste em webcam física.
