# CardioIA — Fase 4, Ir Além 1: ética e fairness na visão computacional

> [← Fase 4](../README.md) · Relatório: [`RELATORIO.pdf`](RELATORIO.pdf) ([`.md`](RELATORIO.md)) ·
> Notebook: [`fairness.ipynb`](fairness.ipynb)
> [![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/frakneable/CardioIA/blob/main/fase4/ir_alem_1/fairness.ipynb)

Analisa os vieses do **NIH Chest X-ray** e o desempenho do modelo final da Parte 2 (ResNet50) por
**sexo**, **faixa etária** e **posição do exame (AP/PA)**. Testa também uma mitigação e discute as
implicações éticas.

## 👨‍🎓 Integrantes
- Victor Copque dos Reis — RM566821
- Victor Hugo Ferreira Rolim — RM568006

## 📌 Principais achados

| | Achado |
|---|---|
| Dataset | Cardiomegalia em só 2,5% do NIH, com mais prevalência em mulheres (3,0% × 2,1%). É de um único hospital dos EUA e não tem raça/etnia, então esses grupos não dão para auditar. |
| Posição | Sensibilidade igual em AP e PA, mas **mais falsos alarmes em AP** (FPR 0,33 × 0,20), pelo efeito de projeção, que aumenta a silhueta cardíaca |
| Idade | Acima de 60 anos: FPR 0,375 e AUC 0,766, o pior subgrupo em separação |
| Sexo | Sensibilidade das mulheres 0,78 × homens 0,63 no teste (IC 95% da diferença: [0,066; 0,254]), mas **iguais na validação**. A lacuna não é estável entre amostras. |
| Mitigação | Limiar por sexo calibrado na validação: **sem efeito no teste**, porque a validação não tinha lacuna. Recomendações: mais dados por subgrupo, validação externa e monitoramento contínuo. |

![TPR e FPR por subgrupo](figuras/tpr_fpr_por_grupo.png)

## 📁 Arquivos

| Arquivo | Conteúdo |
|---|---|
| [`fairness.ipynb`](fairness.ipynb) | Notebook executado: limitações do dataset, métricas por grupo, bootstrap e mitigação |
| [`RELATORIO.pdf`](RELATORIO.pdf) | Relatório técnico (2 páginas) |
| [`figuras/`](figuras/) | Prevalência no NIH, TPR/FPR por grupo e efeito da mitigação |
| [`../cardioia_vc/fairness.py`](../cardioia_vc/fairness.py) | `metricas_por_grupo`, `diferencas` e `limiares_por_grupo` (com testes) |

## ▶️ Como rodar

Depende das predições da Parte 2 (`../parte2/predicoes_*.csv`, já no repositório):

```bash
cd fase4/ir_alem_1
../../.venv/bin/jupyter lab fairness.ipynb     # ou o botão "Abrir no Colab"
```
