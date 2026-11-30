# Tabela de literatura

| Referência | Dataset | Modelos / Features | Métricas | Resultados Principais | Limitações / Observações |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Pogorelov et al. (2017)** | Kvasir (4.000 imagens de endoscopia GI, 8 classes) | **Features:** Medidas globais (JCD, Tamura, Color Layout, Edge Histogram).<br>**Modelos:** Random Forest (RF) e Logistic Model Tree (LMT). | Acurácia, Precisão, Recall, F1, MCC. | O melhor resultado foi a combinação de 6 features globais + LMT, com F1-score de 0.747 (cerca de 75% de acerto). Acurácia alta, mas redes neurais (CNN) ainda foram melhores (mas mais lentas). | 1. Dataset é de endoscopia GI, não de endometriose.<br>2. O dataset é perfeitamente balanceado (500 imagens por classe). No mundo real (e no GLENDA), isso não acontece.<br>3. Não avalia o vazamento de quadros vizinhos (viés de vídeo). |

---

## Referências Completas

*   **Pogorelov et al. (2017)**: POGORELOV, Konstantin et al. Kvasir: A Multi-Class Image-Dataset for Computer Aided Gastrointestinal Disease Detection. In: *Proceedings of the 8th ACM on Multimedia Systems Conference (MMSys)*. Taiwan, 2017. p. 1-6.
