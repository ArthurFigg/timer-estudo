class SemSaldoDePausa(Exception):
    """Tentou pausar com o saldo de pausa zerado."""


class AnimacaoDesconhecida(Exception):
    """Pediu uma animação que não está no catálogo."""
