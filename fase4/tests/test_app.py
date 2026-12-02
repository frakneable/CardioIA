"""Fase 4, Parte 2: protótipo Flask (página de upload + API JSON)."""

import io
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "parte2" / "app"))

import app as prototipo  # noqa: E402


class ModeloFalso:
    def __init__(self, prob):
        self.prob = prob
        self.entradas = []

    def predict(self, x, verbose=0):
        self.entradas.append(x)
        return np.full((len(x), 1), self.prob, dtype=np.float32)


def png(modo="L", tamanho=(320, 320), cor=128):
    buf = io.BytesIO()
    Image.new(modo, tamanho, color=cor).save(buf, format="PNG")
    return buf.getvalue()


def cliente(prob=0.8, limiar=0.5):
    modelo = ModeloFalso(prob)
    return prototipo.create_app(carregar_modelo=lambda: modelo, limiar=limiar).test_client(), modelo


def classificar(http, conteudo, nome="rx.png"):
    return http.post("/api/v1/classificar", data={"imagem": (io.BytesIO(conteudo), nome)},
                     content_type="multipart/form-data")


def test_classifica_png_valido():
    http, modelo = cliente(prob=0.8)
    resposta = classificar(http, png())
    corpo = resposta.get_json()
    assert resposta.status_code == 200
    assert corpo["classe"] == "Cardiomegalia" and corpo["probabilidade"] == pytest.approx(0.8)
    assert corpo["limiar"] == 0.5 and corpo["modelo"] and "não é diagnóstico" in corpo["aviso"]
    assert modelo.entradas[0].shape == (1, 224, 224, 3)


def test_abaixo_do_limiar_e_normal():
    http, _ = cliente(prob=0.3)
    assert classificar(http, png()).get_json()["classe"] == "Normal"


@pytest.mark.parametrize("conteudo, nome", [(b"%PDF-1.4 laudo", "laudo.pdf"), ("texto".encode(), "a.txt"), (b"", "vazio.png")])
def test_arquivo_invalido_400(conteudo, nome):
    http, _ = cliente()
    resposta = classificar(http, conteudo, nome)
    assert resposta.status_code == 400 and resposta.get_json()["erro"]


def test_sem_campo_imagem_400():
    http, _ = cliente()
    resposta = http.post("/api/v1/classificar", data={}, content_type="multipart/form-data")
    assert resposta.status_code == 400 and "imagem" in resposta.get_json()["erro"]


def test_pagina_mostra_erro_de_arquivo_invalido():
    http, _ = cliente()
    resposta = http.post("/", data={"imagem": (io.BytesIO(b"%PDF-1.4"), "laudo.pdf")}, content_type="multipart/form-data")
    html = resposta.get_data(as_text=True)
    assert resposta.status_code == 200 and "não é uma imagem válida" in html


def test_pagina_mostra_resultado():
    http, _ = cliente(prob=0.91)
    html = http.post("/", data={"imagem": (io.BytesIO(png()), "rx.png")}, content_type="multipart/form-data").get_data(as_text=True)
    assert "Cardiomegalia" in html and "91" in html and "não é diagnóstico" in html


def test_imagem_rgba_grande_funciona():
    http, _ = cliente()
    assert classificar(http, png("RGBA", (1500, 900), (90, 90, 90, 255))).status_code == 200


def test_sem_modelo_503_e_saude():
    http = prototipo.create_app(carregar_modelo=lambda: None, limiar=0.5).test_client()
    assert http.get("/api/v1/saude").get_json() == {"status": "ok", "modelo": False}
    resposta = classificar(http, png())
    assert resposta.status_code == 503 and resposta.get_json()["erro"] == "modelo indisponível"


def test_download_falho_nao_derruba(tmp_path):
    ausente = tmp_path / "modelo_final.keras"
    assert prototipo.carregar_modelo_padrao(caminho=ausente, url="http://127.0.0.1:9/nao-existe.keras") is None
    assert not ausente.exists()


def test_imagem_gigante_400_e_nao_500():
    http, _ = cliente()
    buf = io.BytesIO()
    Image.new("L", (14000, 14000)).save(buf, format="PNG")
    resposta = classificar(http, buf.getvalue())
    assert resposta.status_code == 400 and resposta.get_json()["erro"]


def test_api_libera_cors_para_o_app_no_navegador():
    http, _ = cliente()
    assert classificar(http, png()).headers["Access-Control-Allow-Origin"] == "*"
    assert classificar(http, b"", "vazio.png").headers["Access-Control-Allow-Origin"] == "*"
    assert "Access-Control-Allow-Origin" not in http.get("/").headers
