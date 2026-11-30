"""Leitura do NIH Chest X-ray a partir do espelho no Hugging Face.

- Imagens: `arudaev/chest-xray-14-320` (Parquet, 320×320, colunas image/labels/filename).
- Metadados: `Data_Entry_2017_v2020.csv`, o CSV oficial do NIH, espelhado em
  `alkzar90/NIH-Chest-X-ray-dataset`.

O índice lê só as colunas leves (filename, labels) de cada arquivo. As imagens
são gravadas em cache local apenas para as linhas escolhidas, e uma nova
execução pula o que já está no disco (retoma downloads interrompidos).
"""

from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

REPO_IMAGENS = "arudaev/chest-xray-14-320"
REPO_META = "alkzar90/NIH-Chest-X-ray-dataset"
ARQUIVO_META = "data/Data_Entry_2017_v2020.csv"
PASTA_DADOS = Path(__file__).resolve().parents[1] / "dados"


def _fs_padrao():
    from huggingface_hub import HfFileSystem

    return HfFileSystem()


def baixar_metadados(pasta: Path = PASTA_DADOS) -> Path:
    """Baixa o CSV oficial de metadados (uma vez só) e devolve o caminho local."""
    from huggingface_hub import hf_hub_download

    destino = Path(pasta) / Path(ARQUIVO_META).name
    if not destino.is_file():
        destino.parent.mkdir(parents=True, exist_ok=True)
        baixado = hf_hub_download(REPO_META, ARQUIVO_META, repo_type="dataset")
        destino.write_bytes(Path(baixado).read_bytes())
    return destino


def indice_do_espelho(fs=None, raiz: str | None = None, pasta: Path = PASTA_DADOS) -> pd.DataFrame:
    """Uma linha por imagem do espelho: filename, labels e onde ela está (shard, row_group, linha)."""
    cache = Path(pasta) / "indice_espelho.parquet"
    if cache.is_file():
        return pd.read_parquet(cache)
    fs = fs or _fs_padrao()
    raiz = raiz or f"datasets/{REPO_IMAGENS}/data"
    partes = []
    for shard in sorted(c for c in fs.ls(raiz, detail=False) if c.endswith(".parquet")):
        with fs.open(shard, "rb") as arquivo:
            pf = pq.ParquetFile(arquivo)
            for rg in range(pf.num_row_groups):
                bloco = pf.read_row_group(rg, columns=["filename", "labels"]).to_pandas()
                bloco["shard"], bloco["row_group"], bloco["linha"] = shard, rg, range(len(bloco))
                partes.append(bloco)
    indice = pd.concat(partes, ignore_index=True)[["filename", "labels", "shard", "row_group", "linha"]]
    cache.parent.mkdir(parents=True, exist_ok=True)
    indice.to_parquet(cache, index=False)
    return indice


def baixar_imagens(indice_sel: pd.DataFrame, pasta: Path = PASTA_DADOS, fs=None, progresso=None) -> list[Path]:
    """Grava `pasta/imagens_320/<filename>` das linhas escolhidas e devolve os caminhos.

    Só abre os row groups que ainda têm imagem faltando. `progresso`, se dado,
    é chamado com (feitos, total) a cada row group processado.
    """
    destino = Path(pasta) / "imagens_320"
    destino.mkdir(parents=True, exist_ok=True)
    grupos = list(indice_sel.groupby(["shard", "row_group"], sort=True))
    fs = fs or (_fs_padrao() if any(not (destino / f).is_file() for f in indice_sel.filename) else None)
    for feitos, ((shard, rg), linhas) in enumerate(grupos, start=1):
        faltando = {f for f in linhas.filename if not (destino / f).is_file()}
        if faltando:
            with fs.open(shard, "rb") as arquivo:
                tabela = pq.ParquetFile(arquivo).read_row_group(int(rg), columns=["image", "filename"])
            for imagem, nome in zip(tabela.column("image").to_pylist(), tabela.column("filename").to_pylist()):
                if nome in faltando:
                    temporario = destino / f".{nome}.parcial"
                    temporario.write_bytes(imagem["bytes"])
                    temporario.rename(destino / nome)         # nunca deixa PNG pela metade
        if progresso:
            progresso(feitos, len(grupos))
    return [destino / f for f in indice_sel.filename]
