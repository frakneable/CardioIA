"""Fase 4, Parte 1: notebook executado, manifest sem vazamento e entregáveis."""

from pathlib import Path

import nbformat
import pandas as pd

DIR = Path(__file__).resolve().parents[1] / "parte1"
NOTEBOOK = DIR / "preprocessamento.ipynb"


def celulas():
    nb = nbformat.read(NOTEBOOK, as_version=4)
    return [c for c in nb.cells if c.cell_type == "code"], [c for c in nb.cells if c.cell_type == "markdown"]


def test_notebook_executado_sem_erros():
    codigo, _ = celulas()
    assert codigo and all(c.execution_count for c in codigo), "notebook precisa estar executado"
    erros = [o for c in codigo for o in c.outputs if o.output_type == "error"]
    assert not erros, erros[0].evalue if erros else ""


def test_notebook_comentado():
    codigo, markdown = celulas()
    fonte = "\n".join(c.source for c in codigo)
    assert len(markdown) >= 12
    for funcao in ("verificar_integridade", "montar_recorte", "dividir_por_paciente", "carregar_imagem", "google.colab"):
        assert funcao in fonte, funcao


def test_manifest_sem_vazamento_e_balanceado():
    manifest = pd.read_csv(DIR / "manifest.csv")
    assert list(manifest.columns) == ["filename", "classe", "split", "paciente", "idade", "sexo", "posicao", "estrato", "sha256"]
    pacientes = {s: set(g.paciente) for s, g in manifest.groupby("split")}
    assert set(pacientes) == {"treino", "validacao", "teste"}
    assert not (pacientes["treino"] & pacientes["validacao"])
    assert not (pacientes["treino"] & pacientes["teste"])
    assert not (pacientes["validacao"] & pacientes["teste"])
    assert abs(manifest.classe.mean() - 0.5) <= 0.01
    fracoes = manifest.split.value_counts(normalize=True)
    assert abs(fracoes["treino"] - 0.70) <= 0.05 and abs(fracoes["validacao"] - 0.15) <= 0.05
    assert manifest.sha256.str.fullmatch(r"[0-9a-f]{64}").all() and manifest.filename.is_unique


def test_entregaveis():
    for arquivo in ("README.md", "RELATORIO.md", "RELATORIO.pdf"):
        assert (DIR / arquivo).is_file(), arquivo
    assert len(list((DIR / "figuras").glob("*.png"))) >= 4
    ignorados = (DIR.parents[1] / ".gitignore").read_text(encoding="utf-8")
    assert "fase4/dados/" in ignorados
