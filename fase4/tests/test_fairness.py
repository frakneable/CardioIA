"""Fase 4, Ir Além 1: métricas de fairness por subgrupo e mitigação por limiar."""

import math

import numpy as np
import pandas as pd
import pytest

from cardioia_vc.fairness import diferencas, limiares_por_grupo, metricas_por_grupo


@pytest.fixture
def pequeno():
    # grupo A: y = 1 1 0 0, pred = 1 0 1 0 → TPR 0,5 · FPR 0,5 · positivos 0,5
    # grupo B: y = 1 1 0 0, pred = 1 1 0 0 → TPR 1,0 · FPR 0,0 · positivos 0,5
    return pd.DataFrame({
        "sexo": ["A"] * 4 + ["B"] * 4,
        "classe": [1, 1, 0, 0, 1, 1, 0, 0],
        "pred": [1, 0, 1, 0, 1, 1, 0, 0],
        "prob": [0.9, 0.4, 0.6, 0.2, 0.8, 0.7, 0.3, 0.1],
    })


def test_metricas_por_grupo_valores_a_mao(pequeno):
    tabela = metricas_por_grupo(pequeno, "sexo")
    assert tabela.loc["A", "n"] == 4 and tabela.loc["B", "n"] == 4
    assert tabela.loc["A", "tpr"] == pytest.approx(0.5) and tabela.loc["B", "tpr"] == pytest.approx(1.0)
    assert tabela.loc["A", "fpr"] == pytest.approx(0.5) and tabela.loc["B", "fpr"] == pytest.approx(0.0)
    assert tabela.loc["A", "taxa_positivos"] == pytest.approx(0.5) and tabela.loc["B", "taxa_positivos"] == pytest.approx(0.5)
    assert tabela.loc["A", "auc"] == pytest.approx(0.75) and tabela.loc["B", "auc"] == pytest.approx(1.0)


def test_diferencas(pequeno):
    d = diferencas(metricas_por_grupo(pequeno, "sexo"))
    assert d["paridade_demografica"] == pytest.approx(0.0)
    assert d["igualdade_oportunidade"] == pytest.approx(0.5)
    assert d["equalized_odds"] == pytest.approx(0.5)


def test_grupo_com_uma_classe_so_tem_auc_nan():
    df = pd.DataFrame({"faixa": ["80+"] * 3 + ["40-49"] * 2, "classe": [1, 1, 1, 0, 1],
                       "pred": [1, 0, 1, 0, 1], "prob": [0.9, 0.3, 0.8, 0.2, 0.7]})
    tabela = metricas_por_grupo(df, "faixa")
    assert math.isnan(tabela.loc["80+", "auc"]) and math.isnan(tabela.loc["80+", "fpr"])
    assert tabela.loc["80+", "tpr"] == pytest.approx(2 / 3)


def test_limiares_por_grupo_igualam_tpr():
    rng = np.random.default_rng(0)
    n = 2000
    grupo = np.repeat(["A", "B"], n // 2)
    classe = rng.integers(0, 2, n)
    deslocamento = np.where(grupo == "A", 0.0, -0.15)        # o modelo "enxerga pior" o grupo B
    prob = np.clip(0.3 + 0.4 * classe + deslocamento + rng.normal(0, 0.1, n), 0, 1)
    df = pd.DataFrame({"sexo": grupo, "classe": classe, "prob": prob})

    limiares = limiares_por_grupo(df, "sexo", tpr_alvo=0.85)
    assert set(limiares) == {"A", "B"} and limiares["B"] < limiares["A"]
    df["pred"] = (df.prob >= df.sexo.map(limiares)).astype(int)
    tpr = metricas_por_grupo(df, "sexo")["tpr"]
    assert abs(tpr["A"] - tpr["B"]) <= 0.01


# --- notebook e entregáveis do Ir Além 1 -------------------------------------

from pathlib import Path  # noqa: E402

import nbformat  # noqa: E402

DIR = Path(__file__).resolve().parents[1] / "ir_alem_1"


def test_notebook_executado_com_as_tres_analises():
    nb = nbformat.read(DIR / "fairness.ipynb", as_version=4)
    codigo = [c for c in nb.cells if c.cell_type == "code"]
    assert codigo and all(c.execution_count for c in codigo)
    assert not [o for c in codigo for o in c.outputs if o.output_type == "error"]
    fonte = "\n".join(c.source for c in codigo)
    for trecho in ('"sexo"', '"faixa_ampla"', '"posicao"', "metricas_por_grupo", "diferencas", "limiares_por_grupo"):
        assert trecho in fonte, trecho


def test_entregaveis_ir_alem_1():
    for arquivo in ("README.md", "RELATORIO.md", "RELATORIO.pdf"):
        assert (DIR / arquivo).is_file(), arquivo
    paginas = (DIR / "RELATORIO.pdf").read_bytes().count(b"/Type /Page") - (DIR / "RELATORIO.pdf").read_bytes().count(b"/Type /Pages")
    assert 1 <= paginas <= 2
    assert len(list((DIR / "figuras").glob("*.png"))) >= 2
