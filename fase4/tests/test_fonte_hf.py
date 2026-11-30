"""Fase 4, Parte 1: leitura do espelho do Hugging Face com cache e retomada."""

import io

import fsspec
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from PIL import Image

from cardioia_vc.fonte_hf import baixar_imagens, indice_do_espelho


def png(valor):
    buf = io.BytesIO()
    Image.new("L", (8, 8), color=valor).save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture
def espelho_local(tmp_path):
    """Dois shards com 3 row groups de 1–2 linhas cada (9 linhas no total)."""
    raiz = tmp_path / "espelho"
    raiz.mkdir()
    n = 0
    for shard in ("train-00000-of-00002.parquet", "train-00001-of-00002.parquet"):
        escritor = None
        for tamanho in (2, 1, 2) if shard.startswith("train-00000") else (2, 1, 1):
            nomes = [f"{n + k:08d}_000.png" for k in range(tamanho)]
            tabela = pa.table({
                "image": [{"bytes": png(10 * (n + k)), "path": nome} for k, nome in enumerate(nomes)],
                "labels": ["Cardiomegaly" if (n + k) % 2 else "No Finding" for k in range(tamanho)],
                "filename": nomes,
            })
            n += tamanho
            escritor = escritor or pq.ParquetWriter(raiz / shard, tabela.schema)
            escritor.write_table(tabela)
        escritor.close()
    return raiz


class FsEspiao:
    """Repassa para o sistema de arquivos local."""

    def __init__(self):
        self.fs = fsspec.filesystem("file")

    def ls(self, caminho, detail=False):
        return self.fs.ls(caminho, detail=detail)

    def open(self, caminho, modo="rb"):
        return self.fs.open(caminho, modo)


def test_indice_le_so_colunas_leves(espelho_local, tmp_path):
    indice = indice_do_espelho(fs=FsEspiao(), raiz=str(espelho_local), pasta=tmp_path / "cache")
    assert len(indice) == 9
    assert list(indice.columns) == ["filename", "labels", "shard", "row_group", "linha"]
    linha = indice.set_index("filename").loc["00000003_000.png"]
    assert linha.shard.endswith("train-00000-of-00002.parquet") and linha.row_group == 2 and linha.linha == 0
    assert (tmp_path / "cache" / "indice_espelho.parquet").is_file()   # cacheado


def test_baixar_so_selecionadas(espelho_local, tmp_path):
    fs = FsEspiao()
    indice = indice_do_espelho(fs=fs, raiz=str(espelho_local), pasta=tmp_path)
    sel = indice[indice.filename.isin(["00000001_000.png", "00000007_000.png"])]
    caminhos = baixar_imagens(sel, pasta=tmp_path, fs=fs)
    assert sorted(p.name for p in caminhos) == ["00000001_000.png", "00000007_000.png"]
    assert sorted(p.name for p in (tmp_path / "imagens_320").iterdir()) == ["00000001_000.png", "00000007_000.png"]
    assert Image.open(caminhos[0]).size == (8, 8)


def test_retoma_download_interrompido(espelho_local, tmp_path, monkeypatch):
    fs = FsEspiao()
    indice = indice_do_espelho(fs=fs, raiz=str(espelho_local), pasta=tmp_path)
    sel = indice[indice.filename.isin(["00000001_000.png", "00000007_000.png"])]
    (tmp_path / "imagens_320").mkdir()
    (tmp_path / "imagens_320" / "00000001_000.png").write_bytes(png(1))   # já baixada antes da queda

    lidos = []
    original = pq.ParquetFile.read_row_group

    def espiao(self, i, columns=None, **kw):
        if columns and "image" in columns:
            lidos.append(i)
        return original(self, i, columns=columns, **kw)

    monkeypatch.setattr(pq.ParquetFile, "read_row_group", espiao)
    caminhos = baixar_imagens(sel, pasta=tmp_path, fs=fs)
    assert len(lidos) == 1                       # só o row group do arquivo que faltava
    assert sorted(p.name for p in caminhos) == ["00000001_000.png", "00000007_000.png"]
