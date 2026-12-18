"""Desenho de um lutador em pixel art, sempre virado para a direita.

Cada função devolve uma imagem pequena com os pés no ponto PES; quem desenha
espelha a imagem quando o lutador olha para a esquerda.
"""

import math
from dataclasses import dataclass

import pygame

from timer_estudo.animacoes.boneco import CONTORNO, PELE
from timer_estudo.animacoes.cores import Cor
from timer_estudo.animacoes.luta import Membros

TAMANHO = (40, 48)
PES = (20, 44)
TIGELA, ARROZ, HASHI = (240, 240, 235), (250, 250, 250), (150, 110, 70)


@dataclass(frozen=True)
class Visual:
    kimono: Cor
    faixa: Cor
    cabelo: Cor
    espetado: bool  # cabelo espetado; senão, curto com bandana
    bandana: Cor = (200, 40, 50)


def _membro(tela, inicio, angulo: float, tamanho: float, cor: Cor, ponta: Cor):
    fim = (
        round(inicio[0] + math.cos(angulo) * tamanho),
        round(inicio[1] + math.sin(angulo) * tamanho),
    )
    pygame.draw.line(tela, cor, inicio, fim, 2)
    pygame.draw.rect(tela, ponta, (fim[0] - 1, fim[1] - 1, 2, 2))
    return fim


def _cabeca(tela, visual: Visual, x: int, y: int, olhos_fechados=False) -> None:
    pygame.draw.rect(tela, PELE, (x, y, 6, 6))
    pygame.draw.rect(tela, visual.cabelo, (x - 1, y - 1, 8, 2))
    pygame.draw.rect(tela, visual.cabelo, (x - 1, y, 2, 4))
    if visual.espetado:
        for dx, altura in ((-1, 3), (1, 4), (3, 5), (5, 3)):
            pontas = [(x + dx, y), (x + dx + 2, y), (x + dx, y - altura)]
            pygame.draw.polygon(tela, visual.cabelo, pontas)
    else:
        pygame.draw.line(tela, visual.bandana, (x - 1, y + 1), (x + 6, y + 1))
        pygame.draw.line(tela, visual.bandana, (x - 2, y + 2), (x - 4, y + 4))
    if olhos_fechados:
        pygame.draw.line(tela, CONTORNO, (x + 3, y + 3), (x + 4, y + 3))
    else:
        tela.set_at((x + 4, y + 3), CONTORNO)


def em_pe(visual: Visual, membros: Membros, olhos_fechados=False) -> pygame.Surface:
    tela = pygame.Surface(TAMANHO, pygame.SRCALPHA)
    x, chao = PES
    (bf, tf), (bt, tt), (pf, tpf), (pt, tpt) = membros
    quadril = (x, chao - 11)
    _membro(tela, quadril, pt, tpt, visual.kimono, CONTORNO)
    _membro(tela, quadril, pf, tpf, visual.kimono, CONTORNO)
    _membro(tela, (x - 1, chao - 19), bt, tt, visual.kimono, PELE)
    pygame.draw.rect(tela, visual.kimono, (x - 3, chao - 21, 7, 10))
    pygame.draw.line(tela, visual.faixa, (x - 3, chao - 12), (x + 3, chao - 12))
    pygame.draw.line(tela, PELE, (x, chao - 21), (x + 1, chao - 18))  # gola
    _cabeca(tela, visual, x - 2, chao - 28, olhos_fechados)
    _membro(tela, (x + 2, chao - 19), bf, tf, visual.kimono, PELE)
    return tela


def andando(visual: Visual, passo: float, com_tigela: bool) -> pygame.Surface:
    """Caminhada: pernas alternam com `passo`; com tigela, os braços vão à frente."""
    balanco = math.sin(passo) * 0.5
    bracos = (
        ((-0.3, 7), (-0.2, 7))
        if com_tigela
        else ((1.6 - balanco, 8), (1.6 + balanco, 8))
    )
    membros = (*bracos, (1.57 - balanco, 11), (1.57 + balanco, 11))
    tela = em_pe(visual, membros)
    if com_tigela:
        x, chao = PES
        pygame.draw.rect(tela, TIGELA, (x + 6, chao - 20, 6, 3))
        pygame.draw.rect(tela, ARROZ, (x + 7, chao - 21, 4, 1))
    return tela


def sentado_comendo(visual: Visual, mordida: float, mastigando: bool) -> pygame.Surface:
    """Sentado de pernas cruzadas; `mordida` de 0 (hashi na tigela) a 1 (na boca)."""
    tela = pygame.Surface(TAMANHO, pygame.SRCALPHA)
    x, chao = PES
    balanco = round(math.sin(mordida * math.pi) * 1)
    pygame.draw.rect(tela, visual.kimono, (x - 5, chao - 3, 12, 3))
    pygame.draw.rect(tela, visual.kimono, (x - 3, chao - 13 + balanco, 7, 10))
    pygame.draw.line(tela, visual.faixa, (x - 3, chao - 5), (x + 3, chao - 5))
    _cabeca(tela, visual, x - 2, chao - 20 + balanco, olhos_fechados=mastigando)
    pygame.draw.rect(tela, TIGELA, (x + 4, chao - 10, 6, 3))
    pygame.draw.rect(tela, ARROZ, (x + 5, chao - 11, 4, 1))
    angulo = -math.pi / 2 + 0.9 - 1.4 * mordida
    mao = _membro(tela, (x + 3, chao - 11 + balanco), angulo, 5, visual.kimono, PELE)
    pygame.draw.line(tela, HASHI, mao, (mao[0] + 3, mao[1] - 1))
    return tela
