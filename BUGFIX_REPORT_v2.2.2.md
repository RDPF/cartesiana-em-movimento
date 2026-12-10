# Relatório de correção — v2.2.2

## 1. Tela inicial / Reta dos Inteiros

**Reproduzido.** A v2.2.1 fixava a grade em 3 colunas. Com 7 plugins, a Reta dos Inteiros era colocada na terceira linha; em uma área útil de aproximadamente 705–730 px, essa linha ficava abaixo da janela.

**Correção:** 4 colunas quando existem 7 atividades (layout 4 + 3), cabeçalho mais compacto, janela padrão 1280×720 e área de cartões rolável para ampliação 125/150%.

**Teste:** 7 botões ABRIR integralmente dentro de 1365×705 e 960×620 em escala 100%.

## 2. Caminho Cartesiano não avançava após o acerto

**Reproduzido.** `_round_finished()` só programava avanço automático quando a entrada era Gestos. Em Mouse/Teclado, a rodada ficava concluída e o mesmo enunciado permanecia até o usuário clicar em Novo desafio.

**Correção:** contrato `auto_advance` no plugin. O Caminho Cartesiano o habilita com 900 ms de feedback antes de gerar a próxima rodada. O `App` continua sendo o único responsável pela temporização/lifecycle.

**Teste:** ao acertar em Mouse, a rodada 1 termina; após o timer, a rodada 2 inicia e o alvo é diferente.

## 3. Ponto abaixo do eixo x

A captura mostrava o desafio `(7, -1)` e o marcador abaixo do eixo x. **Isto está correto**: no 7º ano o domínio é `-10..10` e `y=-1` deve aparecer abaixo do eixo x. Não houve inversão de coordenadas.

Para evitar regressão, foi adicionado teste que confirma esse mapeamento e outro que gera 80 rodadas de 6º ano, todas com `x,y >= 0`.

## Resultado de QA

- `xvfb-run -a python -m pytest -q`: **63 passed**
- `python -m compileall -q .`: **OK**
- inspeção visual adicional em 1365×705: os sete cartões aparecem integralmente em 100%.

O gate webcam + MediaPipe físico continua pendente e não é declarado como validado.
