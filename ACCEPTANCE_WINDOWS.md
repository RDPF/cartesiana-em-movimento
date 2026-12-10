# Aceitação em hardware real — Windows

Objetivo: validar o único ponto que a suíte automatizada não mede de verdade: **webcam + driver Windows + OpenCV + MediaPipe + duas mãos**.

## 1. Ambiente limpo

Recomendado: Python 3.12 64-bit.

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Confirme que existe somente uma distribuição OpenCV:

```bat
pip list | findstr /I "opencv mediapipe"
```

A instalação esperada deve conter `mediapipe` e a distribuição OpenCV trazida por ele; não instale `opencv-python` adicionalmente.

## 2. Teste automatizado/manual da câmera

```bat
python tools\camera_acceptance.py --hand Direita --seconds 15
```

Durante os 15 s:

1. mostre as duas mãos;
2. mova o indicador da mão escolhida pelas bordas e centro;
3. abra a mão de confirmação;
4. feche o punho algumas vezes, mantendo a mão indicadora detectável;
5. aguarde o teste de stop/restart.

O relatório `camera_acceptance_report.json` deve ter:

- `frames_received: true`;
- `pointer_detected: true`;
- `confirmation_detected: true`;
- `restart_received_frames: true`;
- `clean_stops: true`.

Nenhuma imagem é salva.

## 3. Teste no aplicativo

Executar:

```bat
python cartesiana_v2.py
```

Percorrer, em Gestos:

- Caminho: pelo menos Simetria e Rotação;
- Robô: montar sequência e **executar apenas por gesto**;
- Controle Aéreo: 2 tentativas;
- Reta: 2 tentativas.

Em cada plugin testar também:

- trocar mão indicadora com punho fechado;
- Gestos → Teclado → Gestos;
- `Novo desafio` com punho ainda fechado;
- voltar ao Início e reabrir o plugin;
- alto contraste;
- escala 150%;
- parar/reabrir câmera indiretamente trocando o modo de entrada.

## 4. Critério de aprovação

A v2.2.4 pode virar uma release estável de sala se, em pelo menos uma máquina (idealmente duas):

- não houver confirmação fantasma observável;
- webcam reiniciar após troca de modo;
- ponteiro atingir bordas sem perda sistemática da mão;
- Robô concluir uma rodada sem mouse;
- nenhum texto ficar invisível no alto contraste;
- CPU permanecer normal com webcam ausente/desconectada;
- encerramento do programa liberar a câmera imediatamente ou assim que o backend devolver `read()`.
