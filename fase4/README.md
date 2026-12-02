# CardioIA — Fase 4: Assistente Cardiológico Virtual com Visão Computacional

> **Fases do projeto:** [Fase 1 — Batimentos de Dados](../README.md) ·
> [Fase 2 — Diagnóstico Automatizado](../fase2/README.md) ·
> [Fase 3 — Monitoramento Contínuo](../fase3/README.md) · Fase 4 (este documento)

Projeto acadêmico FIAP. Nesta fase, o CardioIA aprende a **ler radiografias de tórax**: uma rede
neural convolucional identifica sinais de **cardiomegalia** (coração aumentado) e mostra o
resultado num protótipo web e num app mobile em React Native.

## 👨‍🎓 Integrantes
- Victor Copque dos Reis — RM566821
- Victor Hugo Ferreira Rolim — RM568006

## 📌 O que está entregue

| Parte | Entregável | Arquivo |
|---|---|---|
| 1 | Notebook de pré-processamento (Colab) | [`parte1/preprocessamento.ipynb`](parte1/preprocessamento.ipynb) [![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/frakneable/CardioIA/blob/main/fase4/parte1/preprocessamento.ipynb) |
| 1 | Relatório: etapas e justificativas (2 páginas) | [`parte1/RELATORIO.pdf`](parte1/RELATORIO.pdf) · [`.md`](parte1/RELATORIO.md) |
| 1 | Recorte com procedência (classe, conjunto, SHA-256) | [`parte1/manifest.csv`](parte1/manifest.csv) |
| 2 | Notebook: CNN do zero × ResNet50 (Colab) | [`parte2/cnn_transfer_learning.ipynb`](parte2/cnn_transfer_learning.ipynb) [![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/frakneable/CardioIA/blob/main/fase4/parte2/cnn_transfer_learning.ipynb) |
| 2 | Prints das métricas (curvas, matrizes de confusão, ROC) | [`parte2/figuras/`](parte2/figuras/) · [`parte2/metricas.json`](parte2/metricas.json) |
| 2 | Protótipo de apresentação (Flask: página + API) | [`parte2/app/app.py`](parte2/app/app.py) · [prints](parte2/prints/) |
| 2 | Modelo final (pesos) | [Release `fase4-modelos-v1`](https://github.com/frakneable/CardioIA/releases/tag/fase4-modelos-v1) |
| Ir Além 1 | Notebook de fairness (Colab) | [`ir_alem_1/fairness.ipynb`](ir_alem_1/fairness.ipynb) [![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/frakneable/CardioIA/blob/main/fase4/ir_alem_1/fairness.ipynb) |
| Ir Além 1 | Relatório técnico (2 páginas) | [`ir_alem_1/RELATORIO.pdf`](ir_alem_1/RELATORIO.pdf) · [`.md`](ir_alem_1/RELATORIO.md) |
| Ir Além 2 | App mobile em React Native (Expo): upload e resultado | [`ir_alem_2/app/`](ir_alem_2/app/) · [README](ir_alem_2/README.md) · [prints](ir_alem_2/prints/) |
| Ir Além 2 | Vídeo de até 3 min (YouTube, não listado) | https://youtu.be/wtYGyqPVYu8 |

## Parte 1 — Pré-processamento

- **Dataset:** NIH Chest X-ray (112.120 radiografias), sugerido no enunciado. As imagens vêm de um
  espelho público no Hugging Face (320×320), **conferido linha a linha contra o CSV oficial do NIH**:
  0 divergências.
- **Recorte:** as 2.776 radiografias com cardiomegalia + 2.776 normais **pareadas por posição do
  exame (AP/PA), sexo e faixa etária**, para que a rede não aprenda a posição em vez do coração.
- **Divisão por paciente:** treino 3.885 · validação 831 · teste 836, sem nenhum paciente em dois
  conjuntos.
- **Imagens:** tons de cinza → 224×224 → 3 canais → [0, 1]. Aumento leve só no treino, **sem
  espelhamento** (o coração fica à esquerda).

Detalhes: [`parte1/README.md`](parte1/README.md).

## Parte 2 — CNN do zero × Transfer Learning

| Teste (836 radiografias) | CNN do zero | **ResNet50 (Transfer Learning)** |
|---|---|---|
| AUC | 0,700 | **0,820** |
| Acurácia | 65,4% | **73,7%** |
| Precisão | 64,4% | **72,6%** |
| Recall | 62,9% | **72,6%** |
| F1 | 0,636 | **0,726** |

- O limiar de decisão de cada modelo e a escolha do **modelo final (ResNet50)** foram feitos na
  **validação**; o teste só mediu.
- O **protótipo Flask** recebe a imagem e devolve a classe, a probabilidade e um aviso de que não é
  diagnóstico. Ele expõe a página e a API `POST /api/v1/classificar`.

Detalhes: [`parte2/README.md`](parte2/README.md).

## Ir Além 1 — Ética e fairness

- **Viés do dataset:** cardiomegalia é rara no NIH (2,5%), as imagens vêm de um único hospital dos
  EUA e não há raça/etnia para auditar.
- **Posição do exame:** o modelo dá **mais falsos alarmes em exames AP** (0,33 × 0,20), efeito da
  projeção que aumenta o coração.
- **Idade:** acima de 60 anos, a sensibilidade é a mais alta, mas há mais falsos alarmes (FPR 0,375)
  e a separação é a pior (AUC 0,766).
- **Sexo:** a sensibilidade entre homens e mulheres difere no teste, mas não na validação, ou seja,
  a lacuna não é estável. Por isso, a mitigação por limiar por grupo não teve efeito.
- **Recomendações:** mais dados por subgrupo, validação externa e monitoramento contínuo.

Detalhes: [`ir_alem_1/README.md`](ir_alem_1/README.md).

## Ir Além 2 — App mobile em React Native

Um app **React Native (Expo)** escolhe o raio-X na galeria, envia para a mesma API do protótipo
Flask e mostra a categoria detectada (Cardiomegalia ou Normal) com a probabilidade. Roda no celular
(Expo Go), nos emuladores e no navegador (Expo web).

Vídeo: https://youtu.be/wtYGyqPVYu8 · Detalhes: [`ir_alem_2/README.md`](ir_alem_2/README.md).

## ✅ Critérios do enunciado

| Critério | Onde está |
|---|---|
| Pipeline de pré-processamento (3) | Parte 1: notebook, relatório, `cardioia_vc/` e testes |
| CNN do zero: treino e avaliação (2) | Parte 2, seção 2 do notebook |
| Transfer Learning funcional (2) | Parte 2, seção 3 (ResNet50 + fine-tuning) |
| Resultados num protótipo simples (2) | `parte2/app/` (Flask) + Ir Além 2 |
| Documentação clara (1) | READMEs, relatórios em PDF e notebooks comentados |
| Trabalho em grupo (+1) | 2 integrantes |

## ▶️ Como rodar e validar

```bash
# na raiz do repositório, com o .venv do projeto
.venv/bin/python -m pytest -q                         # testes das fases 1 a 4
.venv/bin/python fase4/parte2/app/app.py              # protótipo em http://127.0.0.1:5050
cd fase4/ir_alem_2/app && npm install && npm run web  # app React Native no navegador: http://localhost:8081
```

O código reutilizável fica em [`cardioia_vc/`](cardioia_vc/): dados, leitura do espelho,
pré-processamento, modelos e fairness. As imagens (~400 MB) e os pesos ficam fora do git: são
baixados na primeira execução.

> **Protótipo acadêmico, não é diagnóstico.** O resultado não substitui a avaliação de um médico.
