# CardioIA — Fase 4, Ir Além 2: app mobile (simulação no navegador)

> [← Fase 4](../README.md) · Backend: [protótipo Flask da Parte 2](../parte2/app/app.py)

**Simulação de um app de celular** que envia uma radiografia de tórax para a API do CardioIA e
mostra a categoria detectada pela rede neural (**Cardiomegalia** ou **Normal**), com a
probabilidade.

A tela roda no navegador, dentro de uma moldura de celular, com **React + Vite**. É o mesmo
formato que o grupo usou no "celular da Dona Maria" da Global Solution: dá para demonstrar o fluxo
de um app mobile sem publicar em loja nem configurar simulador. Num app nativo (React Native), a
tela e a chamada à API seriam as mesmas.

## 👨‍🎓 Integrantes
- Victor Copque dos Reis — RM566821
- Victor Hugo Ferreira Rolim — RM568006

## 🎬 Vídeo

**YouTube (não listado):** _link a adicionar_

## 📱 Telas

| Imagem escolhida | Cardiomegalia | Normal |
|---|---|---|
| ![Imagem escolhida](prints/01-imagem-escolhida.png) | ![Resultado: Cardiomegalia](prints/02-resultado-cardiomegalia.png) | ![Resultado: Normal](prints/03-resultado-normal.png) |

## 🔌 Como funciona

```
Celular simulado (React, porta 5173)  ── POST /api/v1/classificar (multipart, campo "imagem") ──▶  Flask (porta 5050)
                                      ◀── {"classe", "probabilidade", "limiar", "modelo", "aviso"} ──  modelo final da Parte 2
```

- [`app/src/App.jsx`](app/src/App.jsx): a tela do celular, com barra de status, botão **Escolher
  raio-X**, prévia da imagem, botão **Analisar** e cartão de resultado (classe, probabilidade,
  limiar e aviso). Erros da API ou de conexão aparecem na própria tela.
- [`app/src/api.js`](app/src/api.js): função `classificar(arquivo)`, que envia o
  `multipart/form-data` e transforma erros em mensagens.
- [`app/vite.config.js`](app/vite.config.js): em desenvolvimento, encaminha `/api` para o Flask. Para
  o navegador tudo vem da mesma origem, então não há problema de CORS.
- Testes ([`api.test.js`](app/src/api.test.js) e [`App.test.jsx`](app/src/App.test.jsx)): `npm test`.

## ▶️ Como rodar

1. **Backend:** na raiz do repositório, `.venv/bin/python fase4/parte2/app/app.py`. Na primeira vez,
   ele baixa o modelo da [Release](https://github.com/frakneable/CardioIA/releases/tag/fase4-modelos-v1).
2. **Celular simulado:**
   ```bash
   cd fase4/ir_alem_2/app
   npm install
   npm run dev          # http://localhost:5173
   ```
3. Toque em **Escolher raio-X**, selecione uma imagem e toque em **Analisar**.

Para testar, use os dois exemplos versionados em [`fase4/exemplos/`](../exemplos/README.md)
(uma cardiomegalia e um normal do conjunto de teste, que o modelo não viu no treino).

> Protótipo acadêmico, **não é diagnóstico**: o resultado não substitui a avaliação de um médico.
