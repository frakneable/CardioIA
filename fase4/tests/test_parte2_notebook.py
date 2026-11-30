"""Fase 4, Parte 2: notebook de treino executado, métricas e predições coerentes com o manifest."""

import json
from pathlib import Path

import nbformat
import pandas as pd

FASE4 = Path(__file__).resolve().parents[1]
DIR = FASE4 / "parte2"
CHAVES = {"acuracia", "precisao", "recall", "f1", "auc", "matriz"}


def test_notebook_executado_sem_erros_e_com_os_dois_modelos():
    nb = nbformat.read(DIR / "cnn_transfer_learning.ipynb", as_version=4)
    codigo = [c for c in nb.cells if c.cell_type == "code"]
    assert codigo and all(c.execution_count for c in codigo)
    assert not [o for c in codigo for o in c.outputs if o.output_type == "error"]
    fonte = "\n".join(c.source for c in codigo)
    for trecho in ("construir_cnn_zero", "construir_resnet50", "liberar_ultimo_bloco", "EarlyStopping",
                   "escolher_limiar", "google.colab"):
        assert trecho in fonte, trecho
    assert len([c for c in nb.cells if c.cell_type == "markdown"]) >= 12


def test_metricas_dos_dois_modelos_e_final_pela_validacao():
    metricas = json.loads((DIR / "metricas.json").read_text(encoding="utf-8"))
    for modelo in ("cnn_zero", "resnet50"):
        assert CHAVES <= set(metricas[modelo]["validacao"]) and CHAVES <= set(metricas[modelo]["teste"])
        assert 0 < metricas[modelo]["limiar"] < 1
    melhor = max(("cnn_zero", "resnet50"), key=lambda m: metricas[m]["validacao"]["auc"])
    assert metricas["modelo_final"] == melhor


def test_predicoes_so_do_split_certo():
    manifest = pd.read_csv(FASE4 / "parte1" / "manifest.csv")
    for split, arquivo in (("teste", "predicoes_teste.csv"), ("validacao", "predicoes_validacao.csv")):
        pred = pd.read_csv(DIR / arquivo)
        assert list(pred.columns) == ["filename", "classe", "prob", "pred", "sexo", "idade", "faixa", "posicao"]
        assert set(pred.filename) == set(manifest[manifest.split == split].filename)
        assert pred.prob.between(0, 1).all() and set(pred.pred) <= {0, 1}


def test_figuras_das_metricas():
    nomes = {p.name for p in (DIR / "figuras").glob("*.png")}
    assert {"curvas_treino.png", "matrizes_confusao.png", "roc.png"} <= nomes
