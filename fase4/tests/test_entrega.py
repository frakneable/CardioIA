"""Fase 4: README da fase com todos os entregáveis e navegação entre as fases."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
FASE4 = RAIZ / "fase4"


def test_readme_da_fase_aponta_para_todos_os_entregaveis():
    readme = (FASE4 / "README.md").read_text(encoding="utf-8")
    for alvo in ("parte1/preprocessamento.ipynb", "parte1/RELATORIO.pdf", "parte2/cnn_transfer_learning.ipynb",
                 "parte2/app/app.py", "parte2/figuras", "ir_alem_1/fairness.ipynb", "ir_alem_1/RELATORIO.pdf",
                 "ir_alem_2/app", "releases/tag/fase4-modelos-v1", "Victor Hugo Ferreira Rolim"):
        assert alvo in readme, alvo
    assert readme.count("colab.research.google.com/github/frakneable/CardioIA/blob/main/fase4/") >= 3
    for relativo in ("parte1/preprocessamento.ipynb", "parte2/cnn_transfer_learning.ipynb", "ir_alem_1/fairness.ipynb"):
        assert (FASE4 / relativo).is_file(), relativo


def test_fases_anteriores_linkam_a_fase4():
    assert "fase4/README.md" in (RAIZ / "README.md").read_text(encoding="utf-8")
    for fase in ("fase2", "fase3"):
        assert "../fase4/README.md" in (RAIZ / fase / "README.md").read_text(encoding="utf-8"), fase


def test_exemplos_de_raio_x_versionados_para_demonstracao():
    exemplos = FASE4 / "exemplos"
    assert {p.name for p in exemplos.glob("*.png")} >= {"raio-x-cardiomegalia.png", "raio-x-normal.png"}
    for readme in ("parte2/README.md", "ir_alem_2/README.md"):
        assert "exemplos/" in (FASE4 / readme).read_text(encoding="utf-8"), readme


def test_documentacao_cita_limitacao_do_recorte_e_nao_exagera_idade():
    for doc in ("parte1/RELATORIO.md", "parte2/README.md"):
        assert "outros achados" in (FASE4 / doc).read_text(encoding="utf-8"), doc
    readme = (FASE4 / "README.md").read_text(encoding="utf-8")
    assert "acima de 60 anos, o desempenho é pior" not in readme
