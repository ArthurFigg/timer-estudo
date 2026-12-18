ALTURA_CENA = 120
LARGURA_MIN, LARGURA_MAX = 80, 360


def resolucao_cena(largura_janela: int, altura_janela: int) -> tuple[int, int]:
    """Tamanho da cena em pixels de pixel art, na proporção da janela.

    A altura é fixa e a largura acompanha a janela: a cena nunca fica esticada,
    só ganha mais céu e chão dos lados.
    """
    proporcao = largura_janela / max(1, altura_janela)
    largura = round(ALTURA_CENA * proporcao)
    return max(LARGURA_MIN, min(LARGURA_MAX, largura)), ALTURA_CENA
