"""Falhas de domínio da carga e da predição."""


class ModelLoadError(Exception):
    """O artefato não passou na conferência e o processo não deve atender."""


class ModelUnavailable(Exception):
    """O processo está no ar sem um pipeline carregado."""
