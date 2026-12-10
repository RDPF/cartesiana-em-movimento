# Changelog

## 2.2.4

- Corrige a denominação curricular da atividade de reta conforme o ano escolar.
- No 6º ano, o cartão e a tela passam a se chamar **Reta Numérica**, com descrição voltada a números naturais.
- No 7º ano, o nome permanece **Reta dos Inteiros**, com descrição voltada a números inteiros.
- O nome dinâmico também é usado no resumo da sessão.
- A lógica numérica permanece: 0–10 no 6º ano e −10–10 no 7º ano.
- Adicionados testes de regressão para título, descrição e troca de ano.

## 2.2.3

Simplificação do catálogo por decisão de produto.

### Aplicações
- removidas Batalha Cartesiana, Caça ao Tesouro e Corrida Cartesiana;
- permanecem Caminho Cartesiano, Robô no Plano, Controle Aéreo e Reta dos Inteiros;
- as quatro aplicações ficam disponíveis tanto no 6º quanto no 7º ano;
- Reta no 6º ano usa apenas `0..10`, sem gerar negativos.

### Interface
- home reorganizada para grade 2 × 2 nos dois anos.

### QA
- novos testes garantem catálogo de quatro aplicações, ausência dos módulos removidos, paridade entre anos e domínio da Reta no 6º ano;
- suíte completa: **69 passed** sob Xvfb.

## 2.2.2

Correção de regressões visíveis encontradas em teste real da interface.

### Interface
- tela inicial do 7º ano passa de 3 colunas para 4 + 3 cartões;
- Reta dos Inteiros deixa de ficar fora da janela em 1366×768;
- cartões ganham área rolável para escalas 125/150%;
- geometria padrão ajustada para 1280×720, mínimo 960×620.

### Caminho Cartesiano
- autoavanço após acerto também em Mouse/Teclado;
- mensagem de status informa avanço iminente;
- próximo alvo de Pares ordenados é garantidamente diferente do anterior.

### QA
- 6 novas regressões específicas;
- suíte completa: **63 passed** sob Xvfb.

## 2.2.1

Release candidate de sala após auditoria da v2.2.0.

### Correções
- descartada confirmação pendente quando o ponteiro desaparece antes do consumo;
- restart de webcam adiado com segurança quando o backend demora para encerrar;
- thread antiga não pode apagar a referência de uma thread nova;
- modo do Caminho/Reta passa pelo lifecycle global, com reset, log e foco;
- resumo distingue a mesma rodada em sessões diferentes;
- callback de foco cancelado/validado ao trocar de plugin;
- preview não copia frame inalterado.

### Produto/pedagogia
- Robô executável apenas por teclado ou apenas por gestos;
- Controle Aéreo não mostra o destino-resposta;
- Tesouro usa distância em passos + pistas direcionais;
- Batalha do 7º ano usa zona efetiva `−5..5` e frota maior;
- EF07MA03 reservado à Reta dos Inteiros; atividades 2-D do 7º ano registram EF06MA16 como retomada quando não há uma habilidade específica de transformação.

### Acessibilidade
- alto contraste aplicado a canvas e widgets ttk;
- cores de plugins centralizadas na paleta;
- fontes nomeadas e geometrias do canvas respondem imediatamente à escala 100/125/150%;
- áudio de acerto/erro diferenciado no Windows.

### Empacotamento/QA
- removido `opencv-python` explícito para evitar conflito com a dependência OpenCV do MediaPipe;
- adicionados testes de regressão da auditoria e protocolo `tools/camera_acceptance.py`.

## 2.2.0
Resumo/exportação de sessão, diagnóstico e testes ampliados de câmera/teclado.

## 2.1.1
UX/acessibilidade: confirmação estável, autoavanço em Gestos, feedback por eixo, coordenada do cursor, escala e som opcional.

## 2.1.0
Restauração das sete mecânicas pedagógicas; modos geométricos completos no Caminho Cartesiano.

## 2.0.4
Centralização de submissão e remoção do vazamento `ctx.app`; packaging e QA headless.

## 2.0.3
Correções dos bugs críticos de gesto, câmera, loop Tk, mouse e teclado.
