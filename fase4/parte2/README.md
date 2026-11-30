# CardioIA — Fase 4, Parte 2: CNN do zero × Transfer Learning (ResNet50)

> [← Fase 4](../README.md) · Notebook: [`cnn_transfer_learning.ipynb`](cnn_transfer_learning.ipynb)
> [![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/frakneable/CardioIA/blob/main/fase4/parte2/cnn_transfer_learning.ipynb)
> · Protótipo: [`app/app.py`](app/app.py) · Modelo: [Release `fase4-modelos-v1`](https://github.com/frakneable/CardioIA/releases/tag/fase4-modelos-v1)

Classificação de raio-X de tórax em **Cardiomegalia × Normal** com duas abordagens, treinadas e
avaliadas nos mesmos conjuntos da [Parte 1](../parte1/README.md): treino 3.885, validação 831 e
teste 836, divididos por paciente.

## 👨‍🎓 Integrantes
- Victor Copque dos Reis — RM566821
- Victor Hugo Ferreira Rolim — RM568006

## 🧠 Modelos

| | CNN do zero | ResNet50 (Transfer Learning) |
|---|---|---|
| Arquitetura | 4 blocos Conv-BatchNorm-ReLU-MaxPool (32→256 filtros), pooling global, dropout 40% | ResNet50 do ImageNet + pooling global, dropout 30% e sigmoide |
| Treino | até 20 épocas, Adam 1e-3, parada pela AUC da validação (parou na 16ª, pesos da 12ª) | Fase 1: base congelada, 8 épocas, Adam 1e-3. Fase 2: fine-tuning do estágio `conv5`, 6 épocas, Adam 1e-5 |
| Parâmetros treináveis | ~0,4 mi | cabeça + `conv5` (~15 mi) |

Os dois recebem a mesma imagem 224×224×3 em [0, 1]. O **limiar** de decisão de cada modelo foi
escolhido na **validação** (índice de Youden), e o **teste** foi usado só para medir.

## 📊 Resultados no teste (836 radiografias)

| Métrica | CNN do zero | **ResNet50** |
|---|---|---|
| AUC | 0,700 | **0,820** |
| Acurácia | 65,4% | **73,7%** |
| Precisão | 64,4% | **72,6%** |
| Recall (sensibilidade) | 62,9% | **72,6%** |
| F1 | 0,636 | **0,726** |
| Limiar (validação) | 0,511 | 0,410 |

O **modelo final é a ResNet50**, com a maior AUC na validação: 0,853 contra 0,714. Os números
completos de validação e teste estão em [`metricas.json`](metricas.json).

| Curvas de treino | Matrizes de confusão | ROC |
|---|---|---|
| ![Curvas de treino](figuras/curvas_treino.png) | ![Matrizes de confusão](figuras/matrizes_confusao.png) | ![Curva ROC](figuras/roc.png) |

**Leitura dos resultados:**
- **Transfer Learning ganhou em todas as métricas.** Com ~3,9 mil imagens, a CNN do zero precisa
  aprender tudo, de bordas a formas, e oscila muito na validação. A ResNet50 já chega com um
  extrator de características treinado em 1,2 milhão de imagens. O fine-tuning do último estágio
  levou a AUC de validação de 0,785 para 0,853.
- **A ResNet50 ainda melhorava na última época** (AUC de validação 0,851 → 0,853). Mais épocas de
  fine-tuning, imagens maiores ou GPU tendem a melhorar os números.
- **Falsos negativos:** 110 dos 402 casos de cardiomegalia do teste passaram como normais. Numa
  triagem, o limiar pode ser baixado para aumentar a sensibilidade, ao custo de mais falsos alarmes.
- **Limitações:** os rótulos do NIH vêm de laudos processados por NLP e têm ruído. Os casos de
  cardiomegalia podem ter **outros achados** junto (derrame, edema…), enquanto os normais não têm
  nenhum. Parte do que a rede aprende pode ser "radiografia alterada × normal", e não só o tamanho
  do coração. O desempenho por
  sexo, idade e posição do exame é analisado no [Ir Além 1](../ir_alem_1/README.md).

## 🖥️ Protótipo (Flask)

Página com upload de imagem e uma API JSON, que também é consumida pelo app mobile do
[Ir Além 2](../ir_alem_2/README.md).

| Cardiomegalia | Normal |
|---|---|
| ![Resultado: cardiomegalia](prints/01-web-cardiomegalia.png) | ![Resultado: normal](prints/02-web-normal.png) |

```bash
# na raiz do repositório
.venv/bin/python fase4/parte2/app/app.py     # http://127.0.0.1:5050
```

Para testar, envie os exemplos de [`fase4/exemplos/`](../exemplos/README.md) (uma cardiomegalia e um
normal do conjunto de teste).

- Na primeira execução, o modelo final é baixado da
  [Release](https://github.com/frakneable/CardioIA/releases/tag/fase4-modelos-v1) para
  `fase4/modelos/` (fora do git). O arquivo publicado é a ResNet50 salva **sem o estado do
  otimizador**: 95 MB em vez de 215 MB, com predições idênticas.
- **API:**
  - `POST /api/v1/classificar` (multipart, campo `imagem`) → `{"classe", "probabilidade", "limiar", "modelo", "aviso"}`
  - arquivo que não é imagem → 400 com `{"erro": ...}`
  - sem modelo carregado → 503
  - `GET /api/v1/saude` informa se o modelo está carregado

> Protótipo acadêmico, **não é diagnóstico**: o resultado não substitui a avaliação de um médico.

## 📁 Arquivos

| Arquivo | Conteúdo |
|---|---|
| [`cnn_transfer_learning.ipynb`](cnn_transfer_learning.ipynb) | Treino, avaliação e comparação (executado; roda no Colab) |
| [`metricas.json`](metricas.json) | Métricas de validação e teste, limiares e modelo final |
| [`predicoes_teste.csv`](predicoes_teste.csv) · [`predicoes_validacao.csv`](predicoes_validacao.csv) | Probabilidade e decisão do modelo final por imagem |
| [`figuras/`](figuras/) · [`prints/`](prints/) | Gráficos das métricas e telas do protótipo |
| [`app/`](app/) | Protótipo Flask (`app.py`, página e estilo) |
| [`../cardioia_vc/modelos.py`](../cardioia_vc/modelos.py) | Arquiteturas, limiar e métricas |
