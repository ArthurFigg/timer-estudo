from functools import lru_cache

import pygame

BRANCO, CINZA_CLARO = (255, 255, 255), (200, 204, 214)
VERMELHO, ESCURO, CINZA = (228, 0, 43), (24, 26, 34), (110, 114, 124)
VERDE = (38, 140, 92)
FONTE = "Segoe UI"


@lru_cache(maxsize=64)
def fonte(tamanho: int, negrito: bool = False) -> pygame.font.Font:
    return pygame.font.SysFont(FONTE, tamanho, bold=negrito)


def tamanho_letra(altura_janela: int, fracao: float, minimo: int, maximo: int) -> int:
    """Tamanho da letra proporcional à janela, dentro de um limite legível."""
    return max(minimo, min(maximo, round(altura_janela * fracao)))


def escrever(
    tela: pygame.Surface,
    texto: str,
    tamanho: int,
    pos: tuple[int, int],
    cor=BRANCO,
    negrito: bool = False,
    ancora: str = "topleft",
) -> pygame.Rect:
    imagem = fonte(tamanho, negrito).render(texto, True, cor)
    area = imagem.get_rect(**{ancora: pos})
    tela.blit(imagem, area)
    return area


def painel(tela: pygame.Surface, area: pygame.Rect, opacidade: int = 150) -> None:
    """Fundo escuro translúcido para o texto ler bem por cima da animação."""
    camada = pygame.Surface(area.size, pygame.SRCALPHA)
    raio = max(4, area.height // 6)
    pygame.draw.rect(
        camada, (10, 12, 20, opacidade), camada.get_rect(), border_radius=raio
    )
    tela.blit(camada, area)


def etiqueta(tela: pygame.Surface, texto: str, cor=BRANCO) -> None:
    """Texto grande no canto de cima, sempre visível (o relógio do miniplayer)."""
    letra = tamanho_letra(tela.height, 0.17, 14, 60)
    margem = max(4, letra // 4)
    largura = fonte(letra, True).size(texto)[0] + margem * 2
    area = pygame.Rect(margem, margem, largura, round(letra * 1.35))
    painel(tela, area, 130)
    escrever(tela, texto, letra, area.center, cor, True, "center")


def barra_de_baixo(tela: pygame.Surface, info: str) -> tuple[pygame.Rect, int]:
    """Faixa dos controles com uma linha de informação; devolve a área e a letra."""
    letra = tamanho_letra(tela.height, 0.07, 10, 18)
    altura = round(letra * 2.1) * 2 + letra
    barra = pygame.Rect(0, tela.height - altura, tela.width, altura)
    painel(tela, barra.inflate(-8, -6), 170)
    escrever(
        tela,
        info,
        max(9, letra - 2),
        (barra.x + letra, barra.y + letra // 2 + 4),
        CINZA_CLARO,
    )
    return barra, letra


def sobrepor(tela: pygame.Surface, visivel: float, desenhar) -> None:
    """Desenha numa camada à parte e aplica a transparência de uma vez (fade)."""
    if visivel <= 0:
        return
    camada = pygame.Surface(tela.size, pygame.SRCALPHA)
    desenhar(camada)
    camada.set_alpha(round(255 * visivel))
    tela.blit(camada, (0, 0))
