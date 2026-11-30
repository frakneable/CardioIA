# CardioIA — Fase 4, Ir Além 1: ética e fairness na visão computacional

**Integrantes:** Victor Copque dos Reis (RM566821) · Victor Hugo Ferreira Rolim (RM568006)\
**Notebook:** [`fairness.ipynb`](fairness.ipynb) · **Modelo avaliado:** ResNet50 final da Parte 2, AUC 0,820 no teste

## 1. Limitações do dataset (NIH Chest X-ray)

| Limitação | Evidência | Efeito possível |
|---|---|---|
| **Desbalanceamento** | Cardiomegalia em só **2,5%** das 112.120 radiografias | Um modelo treinado no dataset bruto acertaria "chutando normal". Por isso usamos um recorte 1:1. |
| **Prevalência por sexo** | 3,0% nas mulheres × 2,1% nos homens | O modelo pode calibrar diferente por sexo. |
| **Confundidor AP/PA** | No AP (paciente deitado), a projeção **aumenta a silhueta cardíaca** | Um normal em AP pode "parecer" cardiomegalia. Pareamos os normais por posição, sexo e idade (Parte 1). |
| **Origem única** | Um hospital dos EUA (NIH Clinical Center) | Desempenho incerto em outros equipamentos e populações, como as brasileiras. |
| **Atributos ausentes** | Não há raça/etnia nem dados socioeconômicos | **Impossível auditar** esses grupos. |
| **Rótulos por NLP** | Achados extraídos de laudos automaticamente, sem revisão caso a caso | Ruído no rótulo, que limita o desempenho e as conclusões por subgrupo. |

## 2. Métricas de fairness no teste (836 radiografias, limiar global 0,41)

| Grupo | n | TPR (sensibilidade) | FPR (falsos alarmes) | Taxa de positivos | AUC |
|---|---|---|---|---|---|
| Mulheres | 480 | 0,783 | 0,252 | 0,538 | 0,841 |
| Homens | 356 | 0,625 | 0,255 | 0,404 | 0,785 |
| 0–39 anos | 287 | 0,696 | 0,191 | 0,429 | 0,850 |
| 40–59 anos | 346 | 0,722 | 0,229 | 0,480 | 0,829 |
| 60+ anos | 203 | 0,780 | **0,375** | 0,557 | 0,766 |
| AP | 364 | 0,723 | **0,330** | 0,533 | 0,772 |
| PA | 472 | 0,729 | 0,202 | 0,441 | 0,849 |

Maior diferença entre grupos (0 = justo):

| Atributo | Paridade demográfica | Igualdade de oportunidade (ΔTPR) | Equalized odds |
|---|---|---|---|
| Sexo | 0,133 | **0,158** | 0,158 |
| Faixa etária | 0,128 | 0,084 | **0,184** |
| Posição | 0,092 | 0,006 | 0,128 |

![TPR e FPR por subgrupo](figuras/tpr_fpr_por_grupo.png)

## 3. Interpretação

- **Posição:** a sensibilidade é igual em AP e PA, mas o modelo erra mais em **exames normais em AP**
  (FPR de 0,33 contra 0,20). É o efeito de projeção do AP aparecendo no erro, **mesmo com o
  pareamento**: parear iguala a composição das classes, mas não corrige a física da imagem.
- **Idade:** acima de 60 anos há mais falsos alarmes (FPR 0,375) e pior separação (AUC 0,766). É
  coerente com radiografias de idosos, que têm mais achados associados e mais exames em AP.
- **Sexo:** a sensibilidade das mulheres (0,78) é maior que a dos homens (0,63) no teste, com
  IC 95% por bootstrap de **[0,066; 0,254]** para a diferença. Na validação, porém, as duas são
  iguais (0,774 × 0,775). A lacuna **não é estável entre amostras**: com ~200 positivos por
  conjunto, pode ser em parte variação de amostra, mas também não dá para descartar um viés real.

## 4. Mitigação testada: limiar por grupo

Calibramos na **validação** um limiar por sexo para igualar a sensibilidade (alvo 0,774). Como a
validação já não tinha lacuna, os limiares ficaram quase iguais (F 0,406 × M 0,412) e **o teste não
mudou**: ΔTPR continuou em 0,158 e a acurácia em 73,7%.

O resultado negativo é a lição: **uma mitigação só é tão boa quanto os dados que a calibram**, e um
pós-processamento por grupo ainda trata pessoas de forma diferente de propósito, o que exige
justificativa e governança. Para este caso, as práticas mais sólidas são:

1. **Mais dados por subgrupo:** reamostragem ou reponderação no treino, com foco em homens com
   cardiomegalia e em exames AP normais.
2. **Validação externa** em outros hospitais (idealmente brasileiros) antes de qualquer uso.
3. **Monitoramento contínuo** de TPR e FPR por sexo, idade e posição, com intervalos de confiança.
4. ***Model card* e *datasheet*** publicados, deixando limitações e público-alvo explícitos.

## 5. Implicações éticas

Numa triagem, um **falso negativo** atrasa o cuidado de quem tem o coração aumentado, e um **falso
positivo** gera exame extra, custo e ansiedade. Se esses erros se concentram num grupo, o sistema
**distribui o risco de forma desigual**. Imagem médica é **dado pessoal sensível** (LGPD, art. 11),
e um sistema como este deve **apoiar** o médico, nunca decidir sozinho. O CardioIA é um protótipo
acadêmico e não está validado para uso clínico.
