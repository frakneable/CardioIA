"""Fase 4, Parte 1: pré-processamento das imagens e pipeline tf.data."""

import io

import numpy as np
import pytest
from PIL import Image

from cardioia_vc.preprocess import ImagemInvalida, camada_aumento, carregar_imagem, criar_dataset


def bytes_png(modo, tamanho, cor):
    buf = io.BytesIO()
    Image.new(modo, tamanho, color=cor).save(buf, format="PNG")
    return buf.getvalue()


def test_carregar_normaliza_e_replica_canais(tmp_path):
    arquivo = tmp_path / "rx.png"
    imagem = Image.fromarray(np.tile(np.arange(320, dtype=np.uint8)[None, :], (320, 1)), mode="L")
    imagem.save(arquivo)
    x = carregar_imagem(arquivo)
    assert x.shape == (224, 224, 3) and x.dtype == np.float32
    assert x.min() >= 0.0 and x.max() <= 1.0 and x.max() > 0.5
    assert np.array_equal(x[..., 0], x[..., 1]) and np.array_equal(x[..., 1], x[..., 2])


def test_aceita_rgba_retrato_e_grande():
    assert carregar_imagem(bytes_png("RGBA", (300, 500), (200, 10, 10, 128))).shape == (224, 224, 3)
    assert carregar_imagem(bytes_png("RGB", (2000, 2000), (10, 200, 10))).shape == (224, 224, 3)


@pytest.mark.parametrize("conteudo", [b"", b"%PDF-1.4 qualquer coisa", "não é imagem".encode()])
def test_bytes_invalidos_levanta_imagem_invalida(conteudo):
    with pytest.raises(ImagemInvalida):
        carregar_imagem(conteudo)


def test_aumento_nao_espelha():
    nomes = [type(camada).__name__ for camada in camada_aumento().layers]
    assert nomes and "RandomFlip" not in nomes


def test_dataset_lote_e_rotulos(tmp_path):
    caminhos = []
    for i in range(5):
        caminho = tmp_path / f"{i}.png"
        caminho.write_bytes(bytes_png("L", (320, 320), 40 * i))
        caminhos.append(caminho)
    for treino in (False, True):
        x, y = next(iter(criar_dataset(caminhos, [0, 1, 0, 1, 1], lote=32, treino=treino)))
        assert tuple(x.shape) == (5, 224, 224, 3)
        assert y.dtype.name == "float32" and sorted(y.numpy().tolist()) == [0, 0, 1, 1, 1]
