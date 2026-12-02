# CardioIA — Fase 4, Ir Além 2: app mobile em React Native

> [← Fase 4](../README.md) · Backend: [protótipo Flask da Parte 2](../parte2/app/app.py)

App **React Native (Expo)** que envia uma radiografia de tórax para a API do CardioIA e mostra a
categoria detectada pela rede neural (**Cardiomegalia** ou **Normal**), com a probabilidade e o
limiar de decisão.

O mesmo código roda no **celular** (Android/iOS, pelo app Expo Go), nos **emuladores** e no
**navegador** (Expo web, via `react-native-web`).

## 👨‍🎓 Integrantes
- Victor Copque dos Reis — RM566821
- Victor Hugo Ferreira Rolim — RM568006

## 🎬 Vídeo

**YouTube (não listado):** https://youtu.be/wtYGyqPVYu8

## 📱 Telas

| Imagem escolhida | Cardiomegalia | Normal |
|---|---|---|
| ![Imagem escolhida](prints/01-imagem-escolhida.png) | ![Resultado: Cardiomegalia](prints/02-resultado-cardiomegalia.png) | ![Resultado: Normal](prints/03-resultado-normal.png) |

Prints do app rodando no Expo web, com o modelo final real e os exemplos de
[`fase4/exemplos/`](../exemplos/README.md).

## 🔌 Como funciona

```
App React Native (Expo)  ── POST /api/v1/classificar (multipart, campo "imagem") ──▶  Flask (porta 5050)
                         ◀── {"classe", "probabilidade", "limiar", "modelo", "aviso"} ──  ResNet50 da Parte 2
```

- [`app/App.js`](app/App.js): a tela, feita com componentes nativos (`View`, `Text`, `Pressable`,
  `Image`, `TextInput`).
  - Campo **Servidor**, com o endereço do Flask.
  - Botão **Escolher raio-X**, que abre a galeria pelo `expo-image-picker`, e prévia da imagem.
  - Botão **Analisar**.
  - Cartão **Categoria detectada**, com a classe em destaque e uma frase explicando. Mostra
    também a probabilidade, numa barra que marca o limiar, e o aviso de que não é diagnóstico.
  - Erros da API ou de conexão aparecem na própria tela.
- [`app/src/api.js`](app/src/api.js): função `classificar(imagem, servidor)`, que monta o
  `multipart/form-data`.
  - No celular, envia `{uri, name, type}`.
  - No navegador, envia o `File` escolhido.
  - Erros viram mensagens legíveis.
- O Flask devolve `Access-Control-Allow-Origin: *` nas rotas `/api/`, para o Expo web, que roda
  em outra porta, conseguir chamar a API.
- Testes com Jest e Testing Library (`npm test`):
  - [`app/src/api.test.js`](app/src/api.test.js): o envio no celular e no navegador, e os erros.
  - [`app/App.test.js`](app/App.test.js): o fluxo da tela, de escolher e analisar até mostrar
    Cardiomegalia, Normal ou erro.

## ▶️ Como rodar

1. **Backend:** na raiz do repositório, rode `.venv/bin/python fase4/parte2/app/app.py`. Na
   primeira vez, ele baixa o modelo da [Release](https://github.com/frakneable/CardioIA/releases/tag/fase4-modelos-v1).
2. **App:**
   ```bash
   cd fase4/ir_alem_2/app
   npm install
   npm run web          # navegador: http://localhost:8081
   # ou: npm start      # QR code para abrir no celular com o Expo Go
   ```
3. Toque em **Escolher raio-X**, selecione uma imagem e toque em **Analisar**.

**Endereço do servidor** (campo no topo do app):

| Onde o app roda | Endereço |
|---|---|
| Navegador ou simulador do iPhone | `http://localhost:5050` (padrão) |
| Emulador Android | `http://10.0.2.2:5050` (padrão no Android) |
| Celular com Expo Go | `http://<IP do computador>:5050`, com celular e computador na mesma rede Wi-Fi |

Para testar, use os dois exemplos versionados em [`fase4/exemplos/`](../exemplos/README.md): uma
cardiomegalia e um normal do conjunto de teste, que o modelo não viu no treino.

> Protótipo acadêmico, **não é diagnóstico**: o resultado não substitui a avaliação de um médico.
