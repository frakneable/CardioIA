"""Fase 4, Ir Além 2: app React Native (Expo) que consome a API do protótipo."""

import json
from pathlib import Path

DIR = Path(__file__).resolve().parents[1] / "ir_alem_2"
APP = DIR / "app"


def test_projeto_react_native_expo_com_testes():
    pacote = json.loads((APP / "package.json").read_text(encoding="utf-8"))
    deps = set(pacote["dependencies"])
    assert {"react-native", "expo", "expo-image-picker"} <= deps
    assert {"react-native-web", "react-dom"} <= deps, "Expo web precisa destas dependências"
    assert pacote["scripts"]["web"] == "expo start --web" and pacote["scripts"]["test"] == "jest"
    assert pacote["jest"]["preset"] == "jest-expo"
    assert "@testing-library/react-native" in pacote["devDependencies"]
    for arquivo in ("index.js", "app.json", "App.js", "App.test.js", "src/api.js", "src/api.test.js"):
        assert (APP / arquivo).is_file(), arquivo
    assert not (APP / "vite.config.js").exists() and not (APP / "index.html").exists()


def test_tela_usa_componentes_nativos_e_o_contrato_da_api():
    tela = (APP / "App.js").read_text(encoding="utf-8")
    assert "from 'react-native'" in tela and "expo-image-picker" in tela
    assert "classificar(" in tela and "resultado.classe" in tela and "resultado.aviso" in tela
    assert "Categoria detectada" in tela
    api = (APP / "src" / "api.js").read_text(encoding="utf-8")
    assert "/api/v1/classificar" in api and "'imagem'" in api


def test_readme_prints_e_material_local():
    readme = (DIR / "README.md").read_text(encoding="utf-8")
    assert "React Native" in readme and "Vídeo" in readme and "classificar" in readme
    assert "npm run web" in readme and "10.0.2.2" in readme
    assert len(list((DIR / "prints").glob("*.png"))) >= 3
    ignorados = (DIR.parents[1] / ".gitignore").read_text(encoding="utf-8")
    assert "fase4/ir_alem_2/ROTEIRO_VIDEO.md" in ignorados
