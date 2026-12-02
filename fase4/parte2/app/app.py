"""CardioIA Fase 4 — protótipo: classifica um raio-X de tórax em Cardiomegalia × Normal.

Página web com upload (GET/POST /) e API JSON usada pelo app mobile:

    POST /api/v1/classificar   (multipart, campo "imagem")
    GET  /api/v1/saude

O modelo final fica em fase4/modelos/modelo_final.keras. Se não existir, é
baixado da GitHub Release do repositório. Sem modelo, o servidor sobe mesmo
assim e responde 503 em /classificar.

Rodar:  python fase4/parte2/app/app.py   →   http://127.0.0.1:5050
"""

import json
import logging
import sys
from pathlib import Path

import numpy as np
import requests
from flask import Flask, jsonify, render_template, request

FASE4 = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(FASE4))

from cardioia_vc.preprocess import ImagemInvalida, carregar_imagem  # noqa: E402

CAMINHO_MODELO = FASE4 / "modelos" / "modelo_final.keras"
URL_MODELO = "https://github.com/frakneable/CardioIA/releases/download/fase4-modelos-v1/modelo_final.keras"
METRICAS = FASE4 / "parte2" / "metricas.json"
PORTA = 5050
AVISO = ("Protótipo acadêmico (FIAP), não é diagnóstico: o resultado não substitui "
         "a avaliação de um médico.")

log = logging.getLogger("cardioia")


def carregar_modelo_padrao(caminho: Path = CAMINHO_MODELO, url: str = URL_MODELO):
    """Abre o modelo final, baixando da Release se preciso. Devolve None se não conseguir."""
    caminho = Path(caminho)
    if not caminho.is_file():
        try:
            log.info("baixando o modelo de %s", url)
            resposta = requests.get(url, stream=True, timeout=30)
            resposta.raise_for_status()
            caminho.parent.mkdir(parents=True, exist_ok=True)
            parcial = caminho.with_suffix(".parcial")
            with open(parcial, "wb") as arquivo:
                for pedaco in resposta.iter_content(1 << 20):
                    arquivo.write(pedaco)
            parcial.rename(caminho)
        except requests.RequestException as erro:
            log.error("modelo indisponível: não foi possível baixar (%s)", erro)
            return None
    try:
        import keras

        return keras.models.load_model(caminho)
    except Exception as erro:  # arquivo corrompido ou incompatível
        log.error("modelo indisponível: não foi possível abrir %s (%s)", caminho, erro)
        return None


def _info_modelo() -> tuple[str, float]:
    """Nome do modelo final e o limiar escolhido na validação (padrão 0,5)."""
    try:
        metricas = json.loads(METRICAS.read_text(encoding="utf-8"))
        nome = metricas["modelo_final"]
        return nome, float(metricas[nome]["limiar"])
    except (OSError, KeyError, ValueError):
        return "modelo_final", 0.5


def create_app(carregar_modelo=carregar_modelo_padrao, limiar: float | None = None) -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024
    modelo = carregar_modelo()
    nome_modelo, limiar_metricas = _info_modelo()
    limiar = limiar_metricas if limiar is None else limiar

    def classificar_bytes(conteudo: bytes) -> dict:
        if modelo is None:
            raise LookupError("modelo indisponível")
        x = carregar_imagem(conteudo)[None, ...]
        prob = float(np.asarray(modelo.predict(x, verbose=0)).ravel()[0])
        return {
            "classe": "Cardiomegalia" if prob >= limiar else "Normal",
            "probabilidade": round(prob, 4),
            "limiar": round(limiar, 4),
            "modelo": nome_modelo,
            "aviso": AVISO,
        }

    def ler_upload() -> bytes:
        arquivo = request.files.get("imagem")
        if arquivo is None:
            raise ImagemInvalida('envie o arquivo no campo "imagem"')
        return arquivo.read()

    @app.get("/api/v1/saude")
    def saude():
        return jsonify(status="ok", modelo=modelo is not None)

    @app.post("/api/v1/classificar")
    def api_classificar():
        try:
            return jsonify(classificar_bytes(ler_upload()))
        except ImagemInvalida as erro:
            return jsonify(erro=str(erro)), 400
        except LookupError as erro:
            return jsonify(erro=str(erro)), 503

    @app.route("/", methods=["GET", "POST"])
    def pagina():
        resultado = erro = None
        if request.method == "POST":
            try:
                resultado = classificar_bytes(ler_upload())
            except (ImagemInvalida, LookupError) as e:
                erro = str(e)
        return render_template("index.html", resultado=resultado, erro=erro, aviso=AVISO,
                               modelo_ok=modelo is not None)

    @app.after_request
    def liberar_cors_da_api(resposta):
        # O app do Ir Além 2 rodando no navegador (Expo web, porta 8081) chama a API em outra
        # porta. Upload multipart é uma "requisição simples" para o CORS: basta este cabeçalho.
        if request.path.startswith("/api/"):
            resposta.headers["Access-Control-Allow-Origin"] = "*"
        return resposta

    @app.errorhandler(413)
    def grande_demais(_):
        return jsonify(erro="arquivo maior que 20 MB"), 413

    return app


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    create_app().run(host="0.0.0.0", port=PORTA)
