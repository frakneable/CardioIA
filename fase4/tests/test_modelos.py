"""Fase 4, Parte 2: arquiteturas, limiar escolhido na validação e métricas."""

import numpy as np
import pytest

from cardioia_vc.modelos import (
    avaliar,
    construir_cnn_zero,
    construir_resnet50,
    escolher_limiar,
    liberar_ultimo_bloco,
)

LOTE = np.random.default_rng(0).random((2, 224, 224, 3), dtype=np.float32)


def test_cnn_zero_formato():
    saida = construir_cnn_zero()(LOTE, training=False).numpy()
    assert saida.shape == (2, 1) and ((saida > 0) & (saida < 1)).all()


def test_resnet_aceita_0_1_e_base_congelada():
    modelo, base = construir_resnet50(pesos=None)
    assert modelo(LOTE, training=False).shape == (2, 1)
    assert base.trainable is False
    liberar_ultimo_bloco(base)
    treinaveis = {c.name for c in base.layers if c.trainable}
    assert treinaveis and all(nome.startswith("conv5_") for nome in treinaveis)
    assert not base.get_layer("conv4_block6_out").trainable


def test_escolher_limiar_youden():
    y, p = [0, 0, 1, 1], [0.1, 0.4, 0.35, 0.8]
    limiar = escolher_limiar(y, p)
    # J = TPR − FPR: 0.8 → 0.5−0 = 0.5; 0.4 → 0.5−0.5 = 0; 0.35 → 1−0.5 = 0.5; 0.1 → 0.
    # Empate em 0.5: fica o limiar mais alto (menos falsos positivos), 0.8.
    assert limiar == pytest.approx(0.8)
    assert escolher_limiar([0, 0, 1, 1], [0.1, 0.2, 0.7, 0.9]) == pytest.approx(0.7)   # separação perfeita


def test_avaliar_valores_conhecidos():
    m = avaliar([0, 0, 1, 1], [0.2, 0.6, 0.7, 0.9], 0.5)
    assert m["acuracia"] == pytest.approx(0.75)
    assert m["precisao"] == pytest.approx(2 / 3)
    assert m["recall"] == pytest.approx(1.0)
    assert m["f1"] == pytest.approx(0.8)
    assert m["auc"] == pytest.approx(1.0)
    assert m["matriz"] == [[1, 1], [0, 2]]
