"""Métricas de fairness por subgrupo (sexo, faixa etária, posição do exame).

- taxa_positivos: fração classificada como cardiomegalia (paridade demográfica)
- tpr: sensibilidade entre quem tem cardiomegalia (igualdade de oportunidade)
- fpr: falsos alarmes entre os normais (com a TPR, equalized odds)
- auc: separação das probabilidades dentro do grupo (NaN se o grupo tem uma classe só)
"""

import math

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score


def _taxa(numerador, denominador):
    return numerador / denominador if denominador else math.nan


def metricas_por_grupo(df: pd.DataFrame, coluna_grupo: str, y: str = "classe",
                       pred: str = "pred", prob: str = "prob") -> pd.DataFrame:
    linhas = {}
    for grupo, g in df.groupby(coluna_grupo, sort=True):
        positivos, negativos = g[g[y] == 1], g[g[y] == 0]
        linhas[grupo] = {
            "n": len(g),
            "taxa_positivos": float(g[pred].mean()),
            "tpr": _taxa(int(positivos[pred].sum()), len(positivos)),
            "fpr": _taxa(int(negativos[pred].sum()), len(negativos)),
            "auc": float(roc_auc_score(g[y], g[prob])) if g[y].nunique() == 2 else math.nan,
        }
    return pd.DataFrame.from_dict(linhas, orient="index")


def diferencas(tabela: pd.DataFrame) -> dict:
    """Maior diferença entre grupos em cada critério (0 = perfeitamente justo)."""
    amplitude = lambda coluna: float(tabela[coluna].max() - tabela[coluna].min())  # noqa: E731
    return {
        "paridade_demografica": amplitude("taxa_positivos"),
        "igualdade_oportunidade": amplitude("tpr"),
        "equalized_odds": max(amplitude("tpr"), amplitude("fpr")),
    }


def limiares_por_grupo(df_val: pd.DataFrame, coluna_grupo: str, tpr_alvo: float,
                       y: str = "classe", prob: str = "prob") -> dict:
    """Mitigação: um limiar por grupo para que cada um alcance a mesma sensibilidade.

    Calibrado na VALIDAÇÃO: em cada grupo, o limiar é a maior probabilidade que
    ainda classifica pelo menos `tpr_alvo` dos positivos como cardiomegalia.
    """
    limiares = {}
    for grupo, g in df_val.groupby(coluna_grupo, sort=True):
        probs = np.sort(g.loc[g[y] == 1, prob].to_numpy())[::-1]
        if len(probs):
            k = math.ceil(tpr_alvo * len(probs))
            limiares[grupo] = float(probs[k - 1])
    return limiares
