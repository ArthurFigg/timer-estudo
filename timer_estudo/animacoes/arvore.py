import math
import random
from dataclasses import dataclass

import pygame

from timer_estudo.animacoes.campo import Campo
from timer_estudo.animacoes.cores import escurecer

CASCA = (92, 62, 42)
FOLHAS = ((52, 116, 62), (78, 152, 76), (122, 190, 96))
FLOR = (246, 170, 196)

NIVEIS = 5
FIM_GALHOS = 0.75  # galhos crescem até 75% da sessão; folhas e flores fecham o resto
COMPRIMENTO_TRONCO = 26


@dataclass(frozen=True)
class Galho:
    angulo: float  # em relação ao galho pai, em radianos
    comprimento: float
    espessura: int
    inicio: float  # momento da sessão (0 a 1) em que começa a crescer
    fim: float
    nivel: int
    filhos: tuple["Galho", ...]
    atraso_folha: float  # espalha o nascimento das folhas


def _gerar(
    rng: random.Random, nivel: int, comprimento: float, angulo: float, inicio: float
) -> Galho:
    fim = inicio + 0.2 * (0.82**nivel)
    filhos: tuple[Galho, ...] = ()
    if nivel < NIVEIS:
        quantos = 2 if nivel == 0 else rng.choice((2, 2, 3))
        abertura = rng.uniform(0.55, 0.85)
        filhos = tuple(
            _gerar(
                rng,
                nivel + 1,
                comprimento * rng.uniform(0.66, 0.8),
                -abertura + 2 * abertura * i / (quantos - 1) + rng.uniform(-0.15, 0.15),
                fim - (fim - inicio) * 0.2,
            )
            for i in range(quantos)
        )
    espessura = max(1, 5 - nivel)
    return Galho(
        angulo, comprimento, espessura, inicio, fim, nivel, filhos, rng.uniform(0, 0.25)
    )


def _ultimo_fim(galho: Galho) -> float:
    return max([galho.fim, *(_ultimo_fim(f) for f in galho.filhos)])


class CenaArvore:
    """Um broto que vira árvore florida ao longo da sessão; na pausa, anoitece."""

    nome = "Árvore crescendo"

    def __init__(self, semente: int) -> None:
        rng = random.Random(semente)
        self.raiz = _gerar(rng, 0, COMPRIMENTO_TRONCO, 0.0, 0.0)
        self.escala_tempo = _ultimo_fim(self.raiz) / FIM_GALHOS
        self.paisagem = Campo(semente)

    def desenhar(
        self, tela: pygame.Surface, progresso: float, tempo: float, noite: float
    ) -> None:
        self.paisagem.desenhar_fundo(tela, tempo, noite)
        base = (tela.width / 2, self.paisagem.chao(tela) + 1)
        pontas: list[tuple[float, float, Galho]] = []
        self._galho(tela, self.raiz, base, -math.pi / 2, progresso, tempo, pontas)
        self._folhas(tela, pontas, progresso, tempo)
        self.paisagem.desenhar_chao(tela, tempo)
        escurecer(tela, noite)
        self.paisagem.desenhar_luzes(tela, tempo, noite)

    def _galho(
        self, tela, galho: Galho, origem, angulo_pai, progresso, tempo, pontas
    ) -> None:
        fracao = (progresso * self.escala_tempo - galho.inicio) / (
            galho.fim - galho.inicio
        )
        if fracao <= 0:
            return
        fracao = min(1.0, fracao)
        vento = math.sin(tempo * 1.3 + galho.nivel * 0.8) * 0.02 * galho.nivel
        angulo = angulo_pai + galho.angulo + vento
        tamanho = galho.comprimento * fracao
        ponta = (
            origem[0] + math.cos(angulo) * tamanho,
            origem[1] + math.sin(angulo) * tamanho,
        )
        pygame.draw.line(
            tela, CASCA, _arredondar(origem), _arredondar(ponta), galho.espessura
        )
        if galho.nivel == 0 and fracao < 1:
            _broto(tela, ponta, tempo)
        if galho.nivel >= 3:
            pontas.append((ponta[0], ponta[1], galho))
        for filho in galho.filhos:
            self._galho(tela, filho, ponta, angulo, progresso, tempo, pontas)

    def _folhas(self, tela, pontas, progresso: float, tempo: float) -> None:
        for x, y, galho in pontas:
            crescimento = (progresso - 0.45 - galho.atraso_folha) / 0.3
            if crescimento <= 0:
                continue
            raio = 1 + 3 * min(1.0, crescimento)
            balanco = math.sin(tempo * 1.6 + x * 0.2) * 0.8
            for i, cor in enumerate(FOLHAS):
                centro = (round(x + balanco + (i - 1) * 1.5), round(y - i * 1.2))
                pygame.draw.circle(tela, cor, centro, round(raio - i * 0.6))
            if progresso > 0.88 + galho.atraso_folha * 0.4:
                fx, fy = round(x + balanco), round(y - 2)
                pygame.draw.rect(tela, FLOR, (fx - 1, fy, 3, 1))
                pygame.draw.rect(tela, FLOR, (fx, fy - 1, 1, 3))


def _broto(tela: pygame.Surface, ponta: tuple[float, float], tempo: float) -> None:
    """Duas folhinhas no topo do tronco enquanto ele ainda é um broto."""
    x, y = _arredondar(ponta)
    balanco = round(math.sin(tempo * 2) * 0.6)
    pygame.draw.rect(tela, FOLHAS[1], (x - 3 + balanco, y - 2, 3, 2))
    pygame.draw.rect(tela, FOLHAS[2], (x + 1 + balanco, y - 3, 3, 2))


def _arredondar(ponto: tuple[float, float]) -> tuple[int, int]:
    return round(ponto[0]), round(ponto[1])
