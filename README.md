# Cartesiana em Movimento

**Versão 2.2.4 · Renato Dutra Pereira Filho · 2026**

Ambiente educacional interativo para explorar coordenadas, deslocamentos, transformações geométricas e números na reta, voltado ao 6º e ao 7º anos do Ensino Fundamental. Desenvolvido em Python/Tkinter, com apoio de IA generativa (Vibe Coding), sob licença BSD-3-Clause.

![Tela inicial da versão 2.2.4](screenshots/01-abertura.png)

## Aplicações

| Aplicação | Proposta |
|---|---|
| Caminho Cartesiano | Pares ordenados; no 7º ano, polígonos × inteiro, simetria, translação e rotação. |
| Robô no Plano | Planejar e executar uma sequência de deslocamentos. |
| Controle Aéreo | Calcular a nova posição a partir de uma posição inicial e um deslocamento. |
| Reta Numérica / Reta dos Inteiros | Naturais de 0 a 10 no 6º ano; inteiros de −10 a 10 no 7º ano. |

As quatro aplicações estão disponíveis nos dois anos, com conteúdos ajustados ao ano. Mouse, teclado e gestos constituem modalidades alternativas de interação; a webcam é opcional. A interface oferece alto contraste e escalas de fonte de 100%, 125% e 150%. Esses recursos não equivalem a uma certificação de acessibilidade universal.

## Instalação e execução

Recomenda-se Python 3.12 de 64 bits, com Tkinter e pip. Não é necessária GPU dedicada. Para quem utiliza Conda/Miniforge, na pasta do projeto:

```bash
conda create -n cartesiana_env python=3.12 tk pip -y
conda activate cartesiana_env
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python cartesiana_v2.py
```

Alternativa com ambiente virtual Python:

```bash
python -m venv .venv
```

Ative com `.venv\Scripts\activate` no Windows ou `source .venv/bin/activate` no Linux. Em distribuições Linux, instale o suporte Tkinter da sua distribuição se necessário. Depois instale `requirements.txt` e execute o programa como acima.

O MediaPipe está fixado em 0.10.21. Não instale uma segunda distribuição OpenCV que forneça `cv2`. As dependências transitivas não estão integralmente congeladas; consulte o relatório de qualidade em caso de incompatibilidade.

## Uso pedagógico

Selecione o ano escolar, a atividade e o modo de entrada. No modo gestual, uma mão aponta e a outra confirma com o punho. Teste iluminação e posicionamento antes da aula. A destreza gestual não deve ser confundida com aprendizagem matemática. Veja [Orientações pedagógicas](docs/ORIENTACOES_PEDAGOGICAS.md) e [Telas](docs/TELAS.md).

## Privacidade

Os quadros de vídeo são processados localmente e não são gravados pelo aplicativo. Configurações e registros de sessão ficam na pasta `.cartesiana_em_movimento` no diretório pessoal; há exportação CSV. Não publique registros de estudantes. Não há garantia de anonimização de arquivos externos ou de todo o ambiente operacional.

## Testes e validação

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Em Linux sem monitor, com Xvfb instalado:

```bash
xvfb-run -a python -m pytest -q
```

Resultado original: 72 testes aprovados sob Xvfb. Reexecução em 10/12/2026: 72 aprovados, com Python 3.13.5, sem MediaPipe instalado; a execução não valida o reconhecimento real de gestos. O autor confirmou em 10/12/2026 que testou a webcam física e ela funcionou. Não foi disponibilizado relatório quantitativo nem checklist completo do protocolo. Veja [QA_REPORT.md](QA_REPORT.md) e [ACCEPTANCE_WINDOWS.md](ACCEPTANCE_WINDOWS.md).

## Estrutura

- `cartesiana_v2.py`: aplicação principal.
- `core/`: núcleo compartilhado.
- `plugins/`: quatro aplicações pedagógicas.
- `tests/`: regressões e testes.
- `tools/`: teste de aceitação da câmera.
- `docs/` e `screenshots/`: documentação e capturas.

## Autoria, licença e citação

Renato Dutra Pereira Filho — Universidade Federal do Rio Grande (FURG). Desenvolvimento com apoio de IA generativa, sob responsabilidade do autor. Licença [BSD-3-Clause](LICENSE); dependências e créditos em [RECURSOS_E-LICENCAS.md](RECURSOS_E-LICENCAS.md).

Para citar: PEREIRA FILHO, Renato Dutra. **Cartesiana em Movimento: ambiente educacional interativo para o ensino de Matemática por reconhecimento de gestos, mouse e teclado.** Versão 2.2.4. Software, 2026. DOI a inserir após publicação no Zenodo. Metadados: [CITATION.cff](CITATION.cff).

Histórico: [CHANGELOG.md](CHANGELOG.md). Arquitetura: [ARCHITECTURE.md](ARCHITECTURE.md).
