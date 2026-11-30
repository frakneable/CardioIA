"""Fase 4, Ir Além 2: app de celular simulado no navegador (React + Vite) que consome a API do protótipo."""

import json
from pathlib import Path

DIR = Path(__file__).resolve().parents[1] / "ir_alem_2"
APP = DIR / "app"


def test_projeto_react_vite_com_testes():
    pacote = json.loads((APP / "package.json").read_text(encoding="utf-8"))
    assert {"react", "react-dom"} <= set(pacote["dependencies"])
    assert {"vite", "vitest"} <= set(pacote["devDependencies"]) and pacote["scripts"]["test"] == "vitest run"
    for arquivo in ("index.html", "vite.config.js", "src/App.jsx", "src/api.js", "src/api.test.js", "src/App.test.jsx"):
        assert (APP / arquivo).is_file(), arquivo


def test_app_usa_o_contrato_da_api_e_o_proxy():
    api = (APP / "src" / "api.js").read_text(encoding="utf-8")
    assert "/api/v1/classificar" in api and "'imagem'" in api
    tela = (APP / "src" / "App.jsx").read_text(encoding="utf-8")
    assert "classificar(" in tela and "resultado.aviso" in tela and "(simulação)" in tela
    assert "http://localhost:5050" in (APP / "vite.config.js").read_text(encoding="utf-8")


def test_readme_prints_e_material_local():
    readme = (DIR / "README.md").read_text(encoding="utf-8")
    assert "Vídeo" in readme and "classificar" in readme and "npm run dev" in readme
    assert len(list((DIR / "prints").glob("*.png"))) >= 3
    ignorados = (DIR.parents[1] / ".gitignore").read_text(encoding="utf-8")
    assert "fase4/ir_alem_2/ROTEIRO_VIDEO.md" in ignorados
