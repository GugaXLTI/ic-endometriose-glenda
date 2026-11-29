"""Funções para extração de características visuais das imagens."""

import cv2
import numpy as np


def extrair_cor_brilho(caminho_imagem):
    """Retorna médias BGR e brilho médio de uma imagem.

    O caminho deve apontar para um arquivo local obtido e usado de forma autorizada.
    """
    imagem = cv2.imread(str(caminho_imagem))
    if imagem is None:
        raise ValueError(f"Não foi possível ler a imagem: {caminho_imagem}")
    b, g, r = cv2.split(imagem)
    brilho = cv2.cvtColor(imagem, cv2.COLOR_BGR2GRAY)
    return {
        "media_azul": float(np.mean(b)),
        "media_verde": float(np.mean(g)),
        "media_vermelho": float(np.mean(r)),
        "brilho_medio": float(np.mean(brilho)),
    }
