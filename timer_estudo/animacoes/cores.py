import pygame

Cor = tuple[int, int, int]

NOITE = (14, 18, 52)


def misturar(a: Cor, b: Cor, t: float) -> Cor:
    t = max(0.0, min(1.0, t))
    return (
        round(a[0] + (b[0] - a[0]) * t),
        round(a[1] + (b[1] - a[1]) * t),
        round(a[2] + (b[2] - a[2]) * t),
    )


def gradiente(tela: pygame.Surface, topo: Cor, base: Cor, ate: int) -> None:
    for y in range(ate):
        pygame.draw.line(tela, misturar(topo, base, y / ate), (0, y), (tela.width, y))


def escurecer(tela: pygame.Surface, noite: float) -> None:
    """Cobre a cena com azul-noite; luzes (lua, estrelas) vêm depois, por cima."""
    if noite <= 0:
        return
    veu = pygame.Surface(tela.size, pygame.SRCALPHA)
    veu.fill((*NOITE, round(170 * min(1.0, noite))))
    tela.blit(veu, (0, 0))
