# Roadmap executado — Cartesiana em Movimento 2.x

## v2.0.3 — Hardening
Concluído: loop Tk resiliente; confirmação por máquina de estados; reset seguro; lifecycle básico da câmera; cliques fora ignorados; bindings locais.

## v2.0.4 — API e qualidade
Concluído: plugins sem referência ao `App`; submissão centralizada; persistência validada; rotação de logs; packaging e testes Tk/Xvfb.

## v2.1.0 — Restauração do produto
Concluído: sete mecânicas próprias; modos geométricos do 7º ano acessíveis e polígonos completos.

## v2.1.1 — UX e acessibilidade
Concluído: confirmação estável, autoavanço em Gestos, feedback por eixo, coordenada do cursor, escala inicial e som opcional.

## v2.2.0 — Consolidação inicial
Concluído: resumo de sessão, CSV, diagnóstico, testes adicionais de câmera/teclado. A auditoria externa mostrou lacunas de contraste, Robô, lifecycle e pedagogia.

## v2.2.1 — Release candidate de sala
Concluído:

- alto contraste completo via paleta central e tema ttk;
- Robô completo por teclado e por gestos;
- lifecycle global para modos internos;
- eliminação da janela residual de confirmação fantasma;
- reinício seguro de webcam após encerramento lento;
- resumo por `session_id + round`;
- escala ao vivo de fontes e geometria;
- BNCC corrigida nos metadados;
- Controle Aéreo passa a exigir cálculo do destino;
- Tesouro usa passos/direção, sem raiz/distância decimal;
- Batalha do 7º ano limitada a zona `−5..5` com frota maior;
- dependências OpenCV/MediaPipe sem dupla distribuição;
- protocolo executável de aceitação em webcam real.

### Gate pendente antes da sala
Executar `tools/camera_acceptance.py` em **pelo menos uma máquina Windows com webcam real** (idealmente duas), em venv limpa Python 3.12, e guardar o relatório JSON. Depois desse gate, a próxima versão pode ser marcada como **v2.2.2 stable/classroom** sem acrescentar novas features.


## v2.2.2 — Correção de interface/fluxo
Concluído:

- home responsiva em 4 + 3 cartões para o 7º ano;
- Reta dos Inteiros integralmente acessível em notebooks 1366×768;
- rolagem dos cartões sob escalas ampliadas;
- autoavanço do Caminho em Mouse/Teclado;
- alvo consecutivo não repetido;
- testes de regressão para dimensões reais observadas em Windows.

### Gate ainda pendente
A release continua aguardando aceitação com webcam + MediaPipe em hardware real. Após esse gate, a próxima versão pode ser marcada como classroom stable.


## v2.2.4 — Simplificação do catálogo
Concluído:

- removidos Batalha Cartesiana, Caça ao Tesouro e Corrida Cartesiana;
- quatro aplicações oficiais mantidas;
- mesmas quatro aplicações disponíveis no 6º e no 7º ano;
- Reta adaptada ao 6º ano sem números negativos;
- home 2 × 2;
- testes de regressão específicos do novo catálogo.
