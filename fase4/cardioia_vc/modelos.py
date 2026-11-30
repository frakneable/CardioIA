"""Os dois classificadores da Parte 2, o limiar de decisão e as métricas.

Os dois modelos recebem a MESMA entrada: imagem 224×224×3 em [0, 1] (saída de
`preprocess.carregar_imagem`). A ResNet50 converte internamente para a escala
que ela espera, então o protótipo não precisa saber qual modelo está usando.
"""

import keras
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)

ENTRADA = (224, 224, 3)
# Médias do ImageNet usadas pela ResNet50 (modo "caffe", em BGR). Como o raio-X
# tem os 3 canais iguais, a troca RGB→BGR não muda nada e só a subtração importa.
MEDIAS_IMAGENET = [103.939, 116.779, 123.68]


def construir_cnn_zero(entrada=ENTRADA) -> keras.Model:
    """CNN simples: 4 blocos Conv-BatchNorm-ReLU-MaxPool, pooling global, dropout e sigmoide."""
    x = entrada_ = keras.Input(entrada, name="imagem")
    for filtros in (32, 64, 128, 256):
        x = keras.layers.Conv2D(filtros, 3, padding="same", use_bias=False)(x)
        x = keras.layers.BatchNormalization()(x)
        x = keras.layers.ReLU()(x)
        x = keras.layers.MaxPooling2D()(x)
    x = keras.layers.GlobalAveragePooling2D()(x)
    x = keras.layers.Dropout(0.4)(x)
    saida = keras.layers.Dense(1, activation="sigmoid", name="cardiomegalia")(x)
    return keras.Model(entrada_, saida, name="cnn_zero")


def construir_resnet50(entrada=ENTRADA, pesos="imagenet") -> tuple[keras.Model, keras.Model]:
    """ResNet50 pré-treinada (base congelada) com cabeça nova. Devolve (modelo, base)."""
    base = keras.applications.ResNet50(include_top=False, weights=pesos, input_shape=entrada)
    base.trainable = False
    x = entrada_ = keras.Input(entrada, name="imagem")
    x = keras.layers.Rescaling(255.0, name="volta_0_255")(x)
    x = keras.layers.Normalization(mean=MEDIAS_IMAGENET, variance=[1.0, 1.0, 1.0], name="medias_imagenet")(x)
    x = base(x, training=False)           # BatchNorm da base sempre em modo inferência
    x = keras.layers.GlobalAveragePooling2D()(x)
    x = keras.layers.Dropout(0.3)(x)
    saida = keras.layers.Dense(1, activation="sigmoid", name="cardiomegalia")(x)
    return keras.Model(entrada_, saida, name="resnet50_tl"), base


def liberar_ultimo_bloco(base: keras.Model) -> None:
    """Fine-tuning: descongela só o último estágio da ResNet50 (camadas conv5_*)."""
    base.trainable = True
    for camada in base.layers:
        camada.trainable = camada.name.startswith("conv5_")


def escolher_limiar(y_val, p_val) -> float:
    """Limiar que maximiza o índice de Youden (sensibilidade + especificidade − 1).

    Calculado na VALIDAÇÃO. No empate, fica o limiar mais alto (menos falsos positivos).
    """
    fpr, tpr, limiares = roc_curve(np.asarray(y_val), np.asarray(p_val), drop_intermediate=False)
    validos = np.isfinite(limiares)
    melhor = np.argmax((tpr - fpr)[validos])
    return float(limiares[validos][melhor])


def avaliar(y, p, limiar) -> dict:
    """Métricas no limiar dado: acurácia, precisão, recall, F1, AUC e matriz [[VN, FP], [FN, VP]]."""
    y, p = np.asarray(y).astype(int), np.asarray(p, dtype=float)
    pred = (p >= limiar).astype(int)
    return {
        "acuracia": float(accuracy_score(y, pred)),
        "precisao": float(precision_score(y, pred, zero_division=0)),
        "recall": float(recall_score(y, pred, zero_division=0)),
        "f1": float(f1_score(y, pred, zero_division=0)),
        "auc": float(roc_auc_score(y, p)),
        "matriz": confusion_matrix(y, pred, labels=[0, 1]).tolist(),
    }
