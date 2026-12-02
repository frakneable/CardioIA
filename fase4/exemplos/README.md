# Exemplos de raio-X para demonstração

Duas radiografias do **conjunto de teste** do NIH Chest X-ray (o modelo não as viu no treino),
para testar o protótipo ([`../parte2/app/`](../parte2/app/app.py)) e o app React Native
([`../ir_alem_2/`](../ir_alem_2/README.md)) sem baixar o dataset.

| Arquivo | Original no NIH | Rótulo real | Probabilidade do modelo final |
|---|---|---|---|
| `raio-x-cardiomegalia.png` | `00030708_000.png` | Cardiomegalia | 95.7% |
| `raio-x-normal.png` | `00017351_001.png` | Normal (No Finding) | 0.9% |

Fonte: NIH Clinical Center, *ChestX-ray8/14* (Wang et al., 2017), redimensionadas para 320×320 pelo espelho `arudaev/chest-xray-14-320`.
