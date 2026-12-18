import math
from dataclasses import dataclass

import pygame

from timer_estudo.animacoes.cores import Cor

PELE, CONTORNO = (236, 188, 150), (40, 30, 30)


@dataclass(frozen=True)
class Visual:
    cabelo: Cor
    roupa: Cor
    calca: Cor


def cabeca(tela: pygame.Surface, x: int, y: int, visual: Visual, olhos_fechados=False):
    """Cabeça 6x6 com cabelo; (x, y) é o canto de cima à esquerda."""
    pygame.draw.rect(tela, PELE, (x, y, 6, 6))
    pygame.draw.rect(tela, visual.cabelo, (x - 1, y - 1, 8, 3))
    pygame.draw.rect(tela, visual.cabelo, (x - 1, y, 2, 4))
    if olhos_fechados:
        pygame.draw.line(tela, CONTORNO, (x + 3, y + 3), (x + 4, y + 3))
    else:
        tela.set_at((x + 4, y + 3), CONTORNO)


def braco(
    tela: pygame.Surface, ombro: tuple[int, int], angulo: float, tamanho: int, cor: Cor
):
    """Braço reto com a mão na ponta; devolve onde a mão ficou."""
    mao = (
        round(ombro[0] + math.cos(angulo) * tamanho),
        round(ombro[1] + math.sin(angulo) * tamanho),
    )
    pygame.draw.line(tela, cor, ombro, mao, 2)
    tela.set_at(mao, PELE)
    return mao


def sentado(tela: pygame.Surface, x: int, chao: int, visual: Visual) -> tuple[int, int]:
    """Corpo sentado num banquinho; devolve o ombro da frente."""
    pygame.draw.rect(tela, (120, 84, 56), (x - 2, chao - 7, 10, 2))  # banquinho
    pygame.draw.line(tela, (120, 84, 56), (x, chao - 5), (x - 1, chao), 1)
    pygame.draw.line(tela, (120, 84, 56), (x + 6, chao - 5), (x + 7, chao), 1)
    pygame.draw.rect(tela, visual.calca, (x, chao - 10, 9, 3))  # coxas
    pygame.draw.rect(tela, visual.calca, (x + 7, chao - 8, 2, 8))  # canela
    pygame.draw.rect(tela, visual.roupa, (x, chao - 19, 6, 9))  # tronco
    return (x + 4, chao - 17)
