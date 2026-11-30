"""Metadados do NIH Chest X-ray, recorte Cardiomegalia × Normal e divisão por paciente.

O recorte usa TODAS as imagens com Cardiomegalia e sorteia o mesmo número de
exames normais ("No Finding") pareados por posição do exame (AP/PA), sexo e
faixa etária. Sem esse pareamento o modelo poderia aprender a reconhecer a
posição do exame ou o perfil do paciente em vez do tamanho do coração.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEMENTE = 42
POSITIVO = "Cardiomegaly"
NEGATIVO = "No Finding"
LIMITE_DIVERGENCIA = 0.05

_COLUNAS_CSV = {
    "Image Index": "filename",
    "Finding Labels": "rotulos",
    "Patient ID": "paciente",
    "Patient Age": "idade",
    "Patient Gender": "sexo",
    "View Position": "posicao",
}


class LimiteDivergenciaExcedido(Exception):
    """O espelho diverge do CSV oficial em mais de 5% das linhas: não seguir."""


def faixa_etaria(idade: int) -> str:
    """Faixa de 10 anos ("0-9", "10-19", ...), com tudo a partir de 80 em "80+"."""
    if idade >= 80:
        return "80+"
    inicio = (int(idade) // 10) * 10
    return f"{inicio}-{inicio + 9}"


def ler_metadados(caminho_csv: Path) -> pd.DataFrame:
    """Lê o Data_Entry_2017 oficial do NIH e padroniza os nomes das colunas."""
    meta = pd.read_csv(caminho_csv, usecols=list(_COLUNAS_CSV)).rename(columns=_COLUNAS_CSV)
    meta["idade"] = meta["idade"].astype(int)
    return meta


def _conjunto(rotulos: str) -> frozenset:
    return frozenset(r.strip() for r in str(rotulos).split("|"))


def verificar_integridade(espelho: pd.DataFrame, meta: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Casa cada linha do espelho (filename, labels) com o CSV oficial.

    Devolve as linhas que existem no CSV e cujo conjunto de rótulos é igual,
    já com as colunas do CSV, e um relatório com o que foi descartado.
    """
    juntos = espelho.merge(meta, on="filename", how="left", indicator=True)
    sem_par = juntos["_merge"] == "left_only"
    bate = ~sem_par & (juntos["labels"].map(_conjunto) == juntos["rotulos"].map(_conjunto))
    total = len(espelho)
    relatorio = {
        "total": total,
        "sem_par": int(sem_par.sum()),
        "rotulo_divergente": int((~sem_par & ~bate).sum()),
    }
    relatorio["fracao_descartada"] = (relatorio["sem_par"] + relatorio["rotulo_divergente"]) / total if total else 0.0
    if relatorio["fracao_descartada"] > LIMITE_DIVERGENCIA:
        raise LimiteDivergenciaExcedido(
            f"{relatorio['fracao_descartada']:.1%} do espelho diverge do CSV oficial "
            f"({relatorio['sem_par']} sem par, {relatorio['rotulo_divergente']} com rótulo diferente)"
        )
    casados = juntos[bate].drop(columns="_merge").reset_index(drop=True)
    return casados, relatorio


def _estrato(posicao: str, sexo: str, faixa: str) -> str:
    return f"{posicao}|{sexo}|{faixa}"


def _faixas_vizinhas(faixa: str, faixas: list[str]) -> list[str]:
    """Outras faixas ordenadas pela distância (a mais nova primeiro no empate)."""
    i = faixas.index(faixa)
    return sorted((f for f in faixas if f != faixa), key=lambda f: (abs(faixas.index(f) - i), faixas.index(f)))


def montar_recorte(meta: pd.DataFrame, semente: int = SEMENTE) -> pd.DataFrame:
    """Todos os positivos + o mesmo número de negativos pareados por estrato.

    Estrato = posição | sexo | faixa etária. Quando um estrato não tem
    negativos suficientes, completa com a faixa etária mais próxima de mesma
    posição e sexo; o negativo completado herda o estrato do positivo que
    pareia (para a contagem por estrato bater), mas mantém a idade real.
    """
    rng = np.random.default_rng(semente)
    dados = meta.copy()
    dados["faixa"] = dados["idade"].map(faixa_etaria)
    dados["estrato"] = [_estrato(p, s, f) for p, s, f in zip(dados.posicao, dados.sexo, dados.faixa)]

    positivos = dados[dados["rotulos"].map(lambda r: POSITIVO in _conjunto(r))].assign(classe=1)
    pool = dados[dados["rotulos"].map(_conjunto) == frozenset({NEGATIVO})]
    pool = pool.iloc[rng.permutation(len(pool))]      # ordem aleatória, fixa pela semente
    disponiveis = {chave: list(g.index) for chave, g in pool.groupby("estrato", sort=True)}
    faixas = [faixa_etaria(i) for i in range(0, 81, 10)]

    escolhidos, estrato_alvo = [], []
    for estrato, qtd in positivos["estrato"].value_counts().sort_index().items():
        posicao, sexo, faixa = estrato.split("|")
        candidatos = [estrato] + [_estrato(posicao, sexo, f) for f in _faixas_vizinhas(faixa, faixas)]
        faltam = qtd
        for chave in candidatos:
            fila = disponiveis.get(chave, [])
            pegos, disponiveis[chave] = fila[:faltam], fila[faltam:]
            escolhidos += pegos
            estrato_alvo += [estrato] * len(pegos)
            faltam -= len(pegos)
            if not faltam:
                break

    negativos = pool.loc[escolhidos].assign(classe=0, estrato=estrato_alvo)
    return pd.concat([positivos, negativos], ignore_index=True)


def dividir_por_paciente(recorte: pd.DataFrame, fracoes=(0.70, 0.15, 0.15), semente: int = SEMENTE) -> pd.DataFrame:
    """Divide em treino/validação/teste sem repetir paciente entre os conjuntos.

    Embaralha os pacientes com a semente e enche treino → validação → teste
    pela contagem acumulada de imagens.
    """
    rng = np.random.default_rng(semente)
    por_paciente = recorte.groupby("paciente").size()
    ordem = por_paciente.index.to_numpy()[rng.permutation(len(por_paciente))]
    acumulado = por_paciente.loc[ordem].cumsum() / len(recorte)
    corte_treino, corte_val = fracoes[0], fracoes[0] + fracoes[1]
    destino = pd.Series(
        np.where(acumulado <= corte_treino, "treino", np.where(acumulado <= corte_val, "validacao", "teste")),
        index=ordem,
    )
    return recorte.assign(split=recorte["paciente"].map(destino))
