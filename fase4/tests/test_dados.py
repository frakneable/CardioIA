"""Fase 4, Parte 1: recorte pareado, integridade do espelho e divisão por paciente."""

import numpy as np
import pandas as pd
import pytest

from cardioia_vc.dados import (
    SEMENTE,
    LimiteDivergenciaExcedido,
    dividir_por_paciente,
    faixa_etaria,
    montar_recorte,
    verificar_integridade,
)


def meta_sintetica(n_pos=30, n_neg=300, semente=0):
    """Metadados no formato de `ler_metadados`, com estratos variados."""
    rng = np.random.default_rng(semente)
    linhas = []
    for i in range(n_pos + n_neg):
        positivo = i < n_pos
        linhas.append({
            "filename": f"{i:08d}_000.png",
            "rotulos": "Cardiomegaly|Effusion" if positivo and i % 2 else ("Cardiomegaly" if positivo else "No Finding"),
            "paciente": i,
            "idade": int(rng.choice([25, 45, 65])),
            "sexo": str(rng.choice(["M", "F"])),
            "posicao": str(rng.choice(["PA", "AP"])),
        })
    return pd.DataFrame(linhas)


def test_faixa_etaria():
    assert faixa_etaria(5) == "0-9"
    assert faixa_etaria(59) == "50-59"
    assert faixa_etaria(80) == "80+"
    assert faixa_etaria(94) == "80+"


def test_recorte_tem_todos_os_positivos_e_negativos_pareados():
    recorte = montar_recorte(meta_sintetica())
    assert (recorte.classe == 1).sum() == 30 and (recorte.classe == 0).sum() == 30
    pos = recorte[recorte.classe == 1].estrato.value_counts().sort_index()
    neg = recorte[recorte.classe == 0].estrato.value_counts().sort_index()
    assert pos.equals(neg)
    assert set(recorte[recorte.classe == 0].rotulos) == {"No Finding"}


def test_estrato_sem_negativo_suficiente_usa_faixa_vizinha():
    linhas = (
        [{"filename": f"p{i}.png", "rotulos": "Cardiomegaly", "paciente": i, "idade": 45, "sexo": "M", "posicao": "AP"} for i in range(3)]
        + [{"filename": "n0.png", "rotulos": "No Finding", "paciente": 10, "idade": 47, "sexo": "M", "posicao": "AP"}]
        + [{"filename": f"v{i}.png", "rotulos": "No Finding", "paciente": 20 + i, "idade": 55, "sexo": "M", "posicao": "AP"} for i in range(5)]
        + [{"filename": f"x{i}.png", "rotulos": "No Finding", "paciente": 40 + i, "idade": 45, "sexo": "F", "posicao": "PA"} for i in range(5)]
    )
    recorte = montar_recorte(pd.DataFrame(linhas))
    neg = recorte[recorte.classe == 0]
    assert len(neg) == 3
    assert "n0.png" in set(neg.filename)
    completados = neg[neg.filename != "n0.png"]
    assert set(completados.filename) <= {f"v{i}.png" for i in range(5)}   # mesma posição e sexo, faixa vizinha
    assert set(neg.posicao) == {"AP"} and set(neg.sexo) == {"M"}


def test_recorte_reprodutivel():
    meta = meta_sintetica()
    a = montar_recorte(meta, semente=SEMENTE)
    b = montar_recorte(meta, semente=SEMENTE)
    assert set(a.filename) == set(b.filename)


def test_divisao_sem_paciente_em_dois_splits():
    linhas = [{"filename": f"a{i}.png", "classe": 1, "paciente": 999} for i in range(3)]
    linhas += [{"filename": f"b{i}.png", "classe": 0, "paciente": 999} for i in range(2)]
    linhas += [{"filename": f"c{p}_{k}.png", "classe": (p + k) % 2, "paciente": p} for p in range(200) for k in range(2)]
    dividido = dividir_por_paciente(pd.DataFrame(linhas))

    assert dividido[dividido.paciente == 999].split.nunique() == 1
    grupos = {s: set(g.paciente) for s, g in dividido.groupby("split")}
    assert set(grupos) == {"treino", "validacao", "teste"}
    assert not (grupos["treino"] & grupos["validacao"]) and not (grupos["treino"] & grupos["teste"]) and not (grupos["validacao"] & grupos["teste"])
    fracoes = dividido.split.value_counts(normalize=True)
    assert abs(fracoes["treino"] - 0.70) <= 0.05
    assert abs(fracoes["validacao"] - 0.15) <= 0.05
    assert abs(fracoes["teste"] - 0.15) <= 0.05


def espelho_e_meta(n=100, sem_par=0, trocados=0):
    meta = pd.DataFrame({
        "filename": [f"{i:08d}_000.png" for i in range(n)],
        "rotulos": ["Cardiomegaly|Effusion" if i % 3 == 0 else "No Finding" for i in range(n)],
        "paciente": list(range(n)), "idade": [50] * n, "sexo": ["M"] * n, "posicao": ["PA"] * n,
    })
    espelho = pd.DataFrame({"filename": meta.filename, "labels": meta.rotulos.str.split("|").map(lambda r: "|".join(reversed(r)))})
    espelho.loc[: sem_par - 1, "filename"] = [f"inexistente_{i}.png" for i in range(sem_par)] if sem_par else espelho.loc[: sem_par - 1, "filename"]
    for i in range(trocados):
        espelho.loc[n - 1 - i, "labels"] = "Hernia"
    return espelho, meta


def test_integridade_descarta_divergentes_e_reporta():
    espelho, meta = espelho_e_meta(sem_par=2, trocados=1)
    casados, relatorio = verificar_integridade(espelho, meta)
    assert len(casados) == 97
    assert relatorio["total"] == 100 and relatorio["sem_par"] == 2 and relatorio["rotulo_divergente"] == 1
    assert relatorio["fracao_descartada"] == pytest.approx(0.03)


def test_integridade_acima_de_5_por_cento_para():
    espelho, meta = espelho_e_meta(sem_par=3, trocados=3)
    with pytest.raises(LimiteDivergenciaExcedido):
        verificar_integridade(espelho, meta)
