"""Ferramentas básicas de avaliação e divisão por grupos."""

from sklearn.model_selection import GroupKFold, cross_validate


def avaliar_com_group_kfold(modelo, X, y, grupos, n_splits=5, scoring=None):
    """Avalia um estimador com GroupKFold para manter grupos separados.

    Escolha grupos coerentes com o desenho do estudo (por exemplo, vídeo ou
    paciente) e um número de divisões compatível com os dados disponíveis.
    """
    cv = GroupKFold(n_splits=n_splits)
    return cross_validate(
        modelo,
        X,
        y,
        groups=grupos,
        cv=cv,
        scoring=scoring,
        return_train_score=False,
    )
