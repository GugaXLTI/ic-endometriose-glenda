"""Utilitários para localizar e carregar dados do projeto."""

from pathlib import Path


def listar_arquivos(diretorio, extensoes=(".png", ".jpg", ".jpeg", ".tif", ".tiff")):
    """Lista recursivamente imagens com extensões conhecidas.

    Args:
        diretorio: Caminho para a pasta local de imagens.
        extensoes: Extensões aceitas, sem distinção entre maiúsculas e minúsculas.

    Returns:
        Lista ordenada de caminhos. Não lê nem copia os arquivos.
    """
    raiz = Path(diretorio)
    if not raiz.is_dir():
        raise FileNotFoundError(f"Diretório não encontrado: {raiz}")
    extensoes_validas = {ext.lower() for ext in extensoes}
    return sorted(
        caminho for caminho in raiz.rglob("*")
        if caminho.is_file() and caminho.suffix.lower() in extensoes_validas
    )
