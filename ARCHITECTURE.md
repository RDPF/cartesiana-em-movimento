# Arquitetura v2.2.4

## Núcleo único

- `GestureEngine`: câmera/MediaPipe, filtro One Euro, mão indicadora, confirmação e lifecycle de start/stop/restart.
- `ConfirmStateMachine`: pose → evento de confirmação, independente de webcam.
- `CartesianEngine`: domínio, mapeamentos e quadrantes.
- `RoundManager`: ciclo, isolamento de rodadas e atualização controlada de prompt.
- `ScoreManager`: acertos, tentativas, sequência e pontos.
- `LayoutManager`: shell único.
- `ThemeManager`: paleta, alto contraste e fontes/escala em tempo real.
- `Persistence`: configuração atômica validada.
- `EventLogger`: JSONL, retenção, resumo por sessão/rodada e exportação CSV.

`AppContext.submit()` é o único caminho de tentativa:

`Input -> plugin -> AppContext.submit -> RoundManager + ScoreManager + EventLogger -> UIBridge`

A `UIBridge` expõe somente efeitos controlados: status, agendamento, som, conclusão de rodada, paleta, nova rodada, fontes e escala. Plugins não recebem o `App`.

Trocas de atividade **dentro do plugin** (por exemplo, modo do Caminho ou da Reta) chamam `UIBridge.new_round()`. Assim passam pelo mesmo reset gestual, logging e restauração de foco das demais rodadas.

## Lifecycle da câmera

- somente `GestureEngine` importa OpenCV/MediaPipe;
- `cap.release()` é garantido em `finally`;
- leitura falha possui espera, sem busy-loop;
- `stop_camera()` tenta `join`;
- se o backend demora mais que o timeout e o usuário pede reinício, a intenção fica em `_restart_pending` e a nova thread só nasce **depois** que a antiga libera a webcam;
- a thread antiga só pode limpar `self._thread` se ainda for a thread registrada como atual;
- `snapshot(since_version)` evita copiar o mesmo frame a 60 Hz.

## Invariantes principais

1. Plugins não importam OpenCV/MediaPipe.
2. Câmera pertence exclusivamente ao `GestureEngine`.
3. Punho sem ponteiro não gera confirmação pendente.
4. Se o ponteiro desaparecer antes do consumo, um evento de confirmação já criado é descartado.
5. Reset/troca de entrada/troca de mão exigem pose aberta antes de nova confirmação.
6. Erro em `plugin.tick()` não mata o loop Tk.
7. Clique fora da área cartesiana é ignorado.
8. Bindings são locais e removidos no fechamento do plugin.
9. Toda tentativa passa por `ctx.submit()`.
10. Nova rodada não herda tentativas nem estado finalizado.
11. Mudanças internas de modo passam pelo lifecycle global de nova rodada.
12. Plugins não alteram diretamente `state.challenge.prompt`; usam `RoundManager.update_prompt()`.
13. Todo `create_text` de plugin define `fill` explicitamente e não há cores hexadecimais fixas nos plugins.
14. Frames da câmera não são persistidos.

15. A tela inicial expõe exatamente quatro aplicações oficiais em uma grade 2 × 2, nos dois anos; ampliação tipográfica usa rolagem em vez de clipping.
16. Plugins podem solicitar autoavanço pelo contrato `auto_advance`, mas a temporização continua pertencendo ao `App`.

## Catálogo oficial v2.2.4

O registro `PLUGINS` contém somente: `path`, `robot`, `air` e `line1d`. Batalha Cartesiana, Caça ao Tesouro e Corrida Cartesiana foram removidos, inclusive seus módulos de implementação.
