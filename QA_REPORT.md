# QA — v2.2.4

## Resultado automatizado

- `python -m compileall -q .`: **OK**
- `python -m pytest -q` sem DISPLAY: **43 passed, 8 skipped**
- `xvfb-run -a python -m pytest -q`: **72 passed**

## Regressões específicas da v2.2.4

- somente `path`, `robot`, `air` e `line1d` estão registrados;
- os módulos `battle.py`, `treasure.py` e `race.py` não fazem parte do pacote;
- as quatro aplicações restantes declaram suporte ao **6º e ao 7º ano**;
- a home exibe exatamente quatro botões **ABRIR** em ambos os anos;
- a home permanece dentro das dimensões de notebook já testadas;
- Reta dos Inteiros no 6º ano usa domínio `0..10`;
- 60 rodadas de cada modo da Reta no 6º ano foram verificadas sem alvo negativo;
- Reta do 7º ano mantém `−10..10` e EF07MA03;
- Caminho mantém autoavanço e domínio não negativo no 6º ano;
- as regressões anteriores de câmera, confirmação, foco, contraste e lifecycle continuam passando.

## Webcam/MediaPipe

O ambiente de construção não valida uma webcam física com MediaPipe real. Os testes automatizados cobrem lifecycle simulado da câmera. Na ocasião da construção, o teste em hardware permanecia pendente pelo protocolo `ACCEPTANCE_WINDOWS.md`.

## Atualização de publicação — 10/12/2026

- Reexecução independente: `xvfb-run -a python -m pytest -q` — **72 passed in 8.66s** (Linux, Python 3.13.5, sem MediaPipe instalado). O resultado não constitui teste de instalação completa das dependências nem de hardware.
- Validação funcional com webcam física: Renato Dutra Pereira Filho confirmou que realizou o teste e que a webcam funcionou satisfatoriamente.
- Não foram fornecidos o modelo da webcam, o ambiente exato, o arquivo `camera_acceptance_report.json` ou resultados detalhados de todos os critérios. Não se afirma aprovação integral do protocolo nem precisão quantitativa.
- A versão do código continua 2.2.4; a revisão é exclusivamente editorial e de empacotamento.
