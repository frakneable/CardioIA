# CardioIA — Fase 4, Parte 1: pré-processamento das radiografias

**Integrantes:** Victor Copque dos Reis (RM566821) · Victor Hugo Ferreira Rolim (RM568006)\
**Notebook:** [`preprocessamento.ipynb`](preprocessamento.ipynb) · **Código:** `fase4/cardioia_vc/`

## Objetivo e dataset

O objetivo é preparar radiografias de tórax para classificar **Cardiomegalia × Normal**.
Cardiomegalia é o coração aumentado, achado que se vê na silhueta cardíaca do raio-X.
O dataset é o **NIH Chest X-ray**, sugerido no enunciado: 112.120 radiografias de 30.805
pacientes, com 14 rótulos de achados.

O original tem ~42 GB, então lemos de dois espelhos públicos no Hugging Face:

- **Imagens:** `arudaev/chest-xray-14-320`, já em 320×320 (~8 GB em Parquet).
- **Metadados:** o CSV oficial do NIH (`Data_Entry_2017_v2020.csv`, via
  `alkzar90/NIH-Chest-X-ray-dataset`), com rótulos, paciente, idade, sexo e posição do exame.

## Etapas e justificativas

| # | Etapa | O que foi feito | Por quê |
|---|---|---|---|
| 1 | **Integridade** | Cada imagem do espelho foi casada com o CSV oficial pelo nome do arquivo, comparando o conjunto de rótulos. Se mais de 5% divergisse, o pipeline pararia. | O espelho é de terceiros. **Resultado: 112.120/112.120 casam, 0 divergências.** |
| 2 | **Recorte** | Todas as **2.776** imagens com `Cardiomegaly`, mais **2.776** `No Finding`. | A cardiomegalia é só 2,5% do NIH. Com classes equilibradas, a rede não "acerta" chutando sempre "normal". |
| 3 | **Pareamento** | Os normais foram sorteados **por estrato** de posição (AP/PA) × sexo × faixa etária de 10 anos, na mesma contagem dos positivos. | Num sorteio livre, os normais teriam 35,4% de exames AP contra 43,7% nas cardiomegalias. O AP amplia a silhueta cardíaca, e a rede poderia aprender a posição em vez do coração. **Depois do pareamento: 43,7% AP e 52,9% mulheres nos dois grupos.** |
| 4 | **Divisão por paciente** | Treino **3.885**, validação **831** e teste **836** (70/15/15), sorteando pacientes com semente 42. | O NIH tem vários exames por pessoa. Separar por imagem deixaria a mesma pessoa no treino e no teste, inflando as métricas. **0 pacientes em mais de um conjunto.** |
| 5 | **Conversão de formato** | PNG/JPEG → tons de cinza. A transparência de RGBA é achatada em fundo preto. | O raio-X é monocromático, e o protótipo precisa aceitar qualquer imagem que o usuário enviar. |
| 6 | **Redimensionamento** | 320×320 → **224×224** (LANCZOS). | É a entrada da ResNet50 e mantém o treino viável em CPU. |
| 7 | **3 canais** | O cinza é replicado em R, G e B. | As redes pré-treinadas no ImageNet esperam 3 canais. |
| 8 | **Normalização** | Pixels ÷ 255 → **[0, 1]**. A ResNet50 converte para a escala do ImageNet dentro do próprio modelo. | Assim os dois modelos e o protótipo recebem exatamente a mesma entrada. |
| 9 | **Aumento de dados (só treino)** | Rotação de ~±10°, zoom de ±8%, brilho e contraste leves. **Sem espelhamento horizontal.** | Dá mais variedade com poucas imagens. Espelhar poria o coração do lado direito, uma anatomia rara (dextrocardia) que confundiria a rede. |
| 10 | **Pipeline e rastreabilidade** | `tf.data` com cache e lotes de 32. O `manifest.csv` traz cada imagem com classe, conjunto, dados demográficos e **SHA-256**. | A Parte 2 parte desse arquivo, e qualquer pessoa consegue conferir que baixou as mesmas imagens. |

![Antes e depois do pré-processamento](figuras/antes_depois.png)

## Resultado

O resultado são **5.552 radiografias** equilibradas e pareadas, conferidas contra a fonte oficial
e divididas sem vazamento entre pacientes. Ficam prontas em 224×224×3 no intervalo [0, 1] para o
treino da CNN do zero e da ResNet50 (Parte 2).

O pipeline é reprodutível: semente fixa, testes automatizados em `fase4/tests/` e um notebook que
roda no Google Colab.

**Limitações:**
- Os rótulos do NIH foram extraídos de laudos por processamento de linguagem natural, então têm ruído.
- Os positivos incluem cardiomegalia com **outros achados** (derrame, edema…), e os negativos são só
  exames sem achado nenhum. A rede pode aprender em parte "alterado × normal", e não só o coração.
- O pareamento controla posição, sexo e idade, mas não outros fatores, como equipamento ou
  gravidade. Esses vieses são analisados no Ir Além 1.
