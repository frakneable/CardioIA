# CardioIA — Fase 4, Parte 1: pré-processamento das radiografias

> [← Fase 4](../README.md) · Relatório: [`RELATORIO.pdf`](RELATORIO.pdf) ([`.md`](RELATORIO.md)) ·
> Notebook: [`preprocessamento.ipynb`](preprocessamento.ipynb)
> [![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/frakneable/CardioIA/blob/main/fase4/parte1/preprocessamento.ipynb)

Prepara o **NIH Chest X-ray** para classificar **Cardiomegalia × Normal**.

## 👨‍🎓 Integrantes
- Victor Copque dos Reis — RM566821
- Victor Hugo Ferreira Rolim — RM568006

## 📌 Resumo

| Etapa | Resultado |
|---|---|
| Fonte | Espelho `arudaev/chest-xray-14-320` (imagens 320×320) + CSV oficial do NIH (metadados) |
| Integridade | 112.120/112.120 imagens casam com o CSV oficial, 0 divergências |
| Recorte | 2.776 cardiomegalias + 2.776 normais pareados por posição (AP/PA), sexo e faixa etária |
| Divisão por paciente | treino 3.885 · validação 831 · teste 836 — nenhum paciente em dois conjuntos |
| Pré-processamento | tons de cinza → 224×224 → 3 canais → [0, 1]; aumento leve sem espelhamento, só no treino |
| Rastreabilidade | [`manifest.csv`](manifest.csv) com classe, conjunto, idade, sexo, posição e SHA-256 de cada imagem |

![Pareamento dos normais](figuras/pareamento.png)

## 📁 Arquivos

| Arquivo | Conteúdo |
|---|---|
| [`preprocessamento.ipynb`](preprocessamento.ipynb) | Notebook comentado e executado (roda no Colab) |
| [`manifest.csv`](manifest.csv) | As 5.552 imagens do recorte |
| [`figuras/`](figuras/) | Pareamento, classes por conjunto, antes/depois e aumento de dados |
| [`../cardioia_vc/dados.py`](../cardioia_vc/dados.py) | Integridade, recorte pareado e divisão por paciente |
| [`../cardioia_vc/fonte_hf.py`](../cardioia_vc/fonte_hf.py) | Leitura do espelho com cache e retomada |
| [`../cardioia_vc/preprocess.py`](../cardioia_vc/preprocess.py) | `carregar_imagem`, aumento de dados e `tf.data` |

## ▶️ Como rodar

```bash
cd fase4/parte1
../../.venv/bin/jupyter lab preprocessamento.ipynb     # ou o botão "Abrir no Colab"
```

A primeira execução baixa o índice do espelho e as 5.552 imagens (~400 MB gravados em
`fase4/dados/`, fora do git). As execuções seguintes reaproveitam o cache.
