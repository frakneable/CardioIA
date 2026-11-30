"""Pré-processamento das radiografias: o mesmo código no treino, no protótipo e no app.

- Converte para tons de cinza (o raio-X é monocromático) e replica em 3 canais,
  formato que a ResNet50 pré-treinada espera.
- Redimensiona para 224×224 (de 320×320 no espelho) com filtro LANCZOS.
- Normaliza para [0, 1]; a ResNet50 aplica o próprio `preprocess_input` dentro do modelo.
- Aumento de dados só no treino, leve e SEM espelhamento horizontal: o coração
  fica à esquerda do paciente, e espelhar criaria uma anatomia impossível.
"""

import io
from pathlib import Path

import keras
import numpy as np
import tensorflow as tf
from PIL import Image, ImageOps, UnidentifiedImageError

from .dados import SEMENTE

TAMANHO = 224


class ImagemInvalida(ValueError):
    """O arquivo enviado não é uma imagem que o Pillow consiga abrir."""


def _para_cinza_8_bits(imagem: Image.Image) -> Image.Image:
    """Tons de cinza em 8 bits. Imagens de 16 bits ou float (comuns em raio-X exportado de
    DICOM) são reescaladas pelo mínimo e máximo, em vez de estourar em branco no corte em 255."""
    if imagem.mode.startswith("I") or imagem.mode == "F":
        valores = np.asarray(imagem, dtype=np.float64)
        menor, maior = float(valores.min()), float(valores.max())
        escala = (valores - menor) / (maior - menor) if maior > menor else np.zeros_like(valores)
        return Image.fromarray(np.round(escala * 255).astype(np.uint8), mode="L")
    return imagem.convert("L")


def carregar_imagem(origem: Path | bytes) -> np.ndarray:
    """Abre um arquivo ou bytes de imagem e devolve float32 (224, 224, 3) em [0, 1]."""
    try:
        fonte = io.BytesIO(origem) if isinstance(origem, (bytes, bytearray)) else origem
        with Image.open(fonte) as imagem:
            imagem.load()
            imagem = ImageOps.exif_transpose(imagem)      # foto de celular em retrato chega na posição certa
            if imagem.mode in ("RGBA", "LA", "P"):
                fundo = Image.new("RGB", imagem.size, "black")
                fundo.paste(imagem.convert("RGBA"), mask=imagem.convert("RGBA").getchannel("A"))
                imagem = fundo
            cinza = _para_cinza_8_bits(imagem).resize((TAMANHO, TAMANHO), Image.LANCZOS)
    except Image.DecompressionBombError as erro:
        raise ImagemInvalida("a imagem é grande demais; envie uma radiografia de até ~90 megapixels") from erro
    except (UnidentifiedImageError, OSError, ValueError) as erro:
        raise ImagemInvalida("o arquivo enviado não é uma imagem válida (use PNG ou JPEG)") from erro
    x = np.asarray(cinza, dtype=np.float32) / 255.0
    return np.repeat(x[..., None], 3, axis=-1)


def camada_aumento() -> keras.Sequential:
    """Variações pequenas de rotação, zoom, brilho e contraste, sem espelhar."""
    return keras.Sequential(
        [
            keras.layers.RandomRotation(0.03, fill_mode="constant", seed=SEMENTE),   # ~±10°
            keras.layers.RandomZoom(0.08, fill_mode="constant", seed=SEMENTE),
            keras.layers.RandomBrightness(0.08, value_range=(0.0, 1.0), seed=SEMENTE),
            keras.layers.RandomContrast(0.1, seed=SEMENTE),
        ],
        name="aumento",
    )


def criar_dataset(caminhos: list[Path], classes: list[int], lote: int = 32, treino: bool = False,
                  semente: int = SEMENTE, cache: str | None = None) -> tf.data.Dataset:
    """Lotes (imagens, rótulos float32). Embaralha e aumenta só quando `treino=True`.

    `cache` (caminho de arquivo) guarda as imagens já pré-processadas em disco
    a partir da 2ª época; sem ele, o cache fica em memória.
    """
    def ler(caminho):
        return carregar_imagem(Path(caminho.numpy().decode()))

    def mapear(caminho, rotulo):
        x = tf.py_function(ler, [caminho], tf.float32)
        x.set_shape((TAMANHO, TAMANHO, 3))
        return x, rotulo

    ds = tf.data.Dataset.from_tensor_slices(([str(c) for c in caminhos], np.asarray(classes, dtype=np.float32)))
    ds = ds.map(mapear, num_parallel_calls=tf.data.AUTOTUNE)
    ds = ds.cache(cache) if cache else ds.cache()
    if treino:
        ds = ds.shuffle(len(caminhos), seed=semente, reshuffle_each_iteration=True)
    ds = ds.batch(lote)
    if treino:
        aumento = camada_aumento()
        ds = ds.map(lambda x, y: (tf.clip_by_value(aumento(x, training=True), 0.0, 1.0), y),
                    num_parallel_calls=tf.data.AUTOTUNE)
    return ds.prefetch(tf.data.AUTOTUNE)
