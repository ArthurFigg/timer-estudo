import math
import random

import pygame

from timer_estudo.animacoes.ceu import Ceu
from timer_estudo.animacoes.cores import Cor, misturar

NEVE, AGUA, BRILHO_AGUA = (240, 244, 250), (56, 104, 160), (170, 210, 240)
MARGEM, MARGEM_CLARA, AREIA = (86, 140, 76), (120, 170, 90), (196, 176, 130)
JUNCO, BARCO, VELA = (70, 110, 60), (120, 80, 50), (245, 240, 225)
ALTURA_CHAO, ALTURA_LAGO = 18, 22


class Lago:
    """Fundo da pintora: a vista que ela pinta, montanhas, lago brilhando e barco."""

    def __init__(self, semente: int, ceu: tuple[Cor, Cor], montanha: Cor) -> None:
        rng = random.Random(semente)
        self.ceu = Ceu(semente, ceu)
        self.montanha = montanha
        self.fase = rng.uniform(0, 6.3)
        self.brilhos = [
            (rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(0, 6.3))
            for _ in range(14)
        ]
        self.juncos = [rng.uniform(0, 1) for _ in range(10)]

    def chao(self, tela: pygame.Surface) -> int:
        return tela.height - ALTURA_CHAO

    def desenhar_fundo(self, tela: pygame.Surface, tempo: float, noite: float) -> None:
        margem = self.chao(tela)
        agua = margem - ALTURA_LAGO
        self.ceu.desenhar(tela, tempo, noite, agua)
        self._montanhas(tela, agua)
        pygame.draw.rect(tela, AGUA, (0, agua, tela.width, ALTURA_LAGO))
        for fx, fy, fase in self.brilhos:
            x = round((fx * tela.width + tempo * 2) % tela.width)
            y = agua + 2 + round(fy * (ALTURA_LAGO - 4))
            comprimento = 2 + round(2 * (0.5 + 0.5 * math.sin(tempo * 1.5 + fase)))
            pygame.draw.line(tela, BRILHO_AGUA, (x, y), (x + comprimento, y))
        self._barco(tela, (tempo * 1.2) % (tela.width + 30) - 15, agua + 6, tempo)

    def _montanhas(self, tela: pygame.Surface, base: int) -> None:
        pontos, neves = [(0, base)], []
        for x in range(0, tela.width + 3, 3):
            altura = 30 - 14 * abs(math.sin(x * 0.035 + self.fase))
            pontos.append((x, round(base - altura)))
            if altura > 24:
                neves.append((x, round(base - altura)))
        pontos.append((tela.width, base))
        pygame.draw.polygon(tela, self.montanha, pontos)
        for x, y in neves:
            pygame.draw.rect(tela, NEVE, (x - 1, y, 4, 2))

    def _barco(self, tela, x: float, y: int, tempo: float) -> None:
        balanco = round(math.sin(tempo * 2) * 0.6)
        x = round(x)
        pygame.draw.polygon(
            tela,
            BARCO,
            [
                (x - 4, y + balanco),
                (x + 4, y + balanco),
                (x + 3, y + 2 + balanco),
                (x - 3, y + 2 + balanco),
            ],
        )
        pygame.draw.line(tela, BARCO, (x, y + balanco), (x, y - 6 + balanco))
        pygame.draw.polygon(
            tela,
            VELA,
            [
                (x + 1, y - 6 + balanco),
                (x + 1, y - 1 + balanco),
                (x + 4, y - 1 + balanco),
            ],
        )

    def desenhar_chao(self, tela: pygame.Surface, tempo: float) -> None:
        topo = self.chao(tela)
        pygame.draw.rect(tela, AREIA, (0, topo, tela.width, 2))
        pygame.draw.rect(tela, MARGEM, (0, topo + 2, tela.width, ALTURA_CHAO))
        for x in range(0, tela.width, 3):
            pygame.draw.line(tela, MARGEM_CLARA, (x, topo + 2), (x, topo + 3))
        for fx in self.juncos:
            x = round(fx * tela.width)
            balanco = round(math.sin(tempo * 1.8 + x * 0.3) * 1.3)
            pygame.draw.line(tela, JUNCO, (x, topo + 1), (x + balanco, topo - 7))
            pygame.draw.rect(tela, BARCO, (x + balanco, topo - 9, 1, 3))

    def desenhar_luzes(self, tela: pygame.Surface, tempo: float, noite: float) -> None:
        agua = self.chao(tela) - ALTURA_LAGO
        self.ceu.desenhar_luzes(tela, tempo, noite, agua)
        if noite > 0.05:  # reflexo da lua na água
            for i in range(4):
                largura = 4 - i + round(math.sin(tempo * 2 + i))
                cor = misturar(AGUA, (230, 235, 210), noite * 0.6)
                pygame.draw.line(
                    tela,
                    cor,
                    (tela.width - 22 - largura, agua + 2 + i * 3),
                    (tela.width - 22 + largura, agua + 2 + i * 3),
                )
