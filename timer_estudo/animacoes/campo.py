import math
import random

import pygame

from timer_estudo.animacoes.ceu import Ceu, morros
from timer_estudo.animacoes.cores import misturar

MORRO_LONGE, MORRO_PERTO = (140, 178, 170), (96, 150, 112)
GRAMA, GRAMA_CLARA, TERRA = (70, 132, 70), (104, 168, 84), (88, 70, 52)
PINHEIRO, COPA, TRONCO = (52, 104, 78), (74, 132, 80), (96, 70, 50)
ARBUSTO, ARBUSTO_CLARO = (54, 112, 60), (88, 156, 78)
FLORES = ((240, 120, 140), (250, 220, 90), (240, 240, 250), (170, 130, 230))
VAGALUME = (230, 255, 140)
ALTURA_CHAO = 18


class Campo:
    """Fundo da árvore: morros, árvores pequenas, arbustos e flores, tudo balançando."""

    def __init__(self, semente: int) -> None:
        rng = random.Random(semente)
        self.ceu = Ceu(semente)
        self.arvores = sorted(
            (
                rng.uniform(0, 1),
                rng.choice(("pinheiro", "redonda")),
                rng.uniform(0.7, 1.2),
            )
            for _ in range(10)
        )
        self.arbustos = [(rng.uniform(0, 1), rng.randint(3, 6)) for _ in range(8)]
        self.flores = [
            (rng.uniform(0, 1), rng.choice(FLORES), rng.uniform(0, 6.3))
            for _ in range(18)
        ]
        self.vagalumes = [
            (rng.uniform(0, 1), rng.uniform(0.55, 0.85), rng.uniform(0, 6.3))
            for _ in range(9)
        ]

    def chao(self, tela: pygame.Surface) -> int:
        return tela.height - ALTURA_CHAO

    def desenhar_fundo(self, tela: pygame.Surface, tempo: float, noite: float) -> None:
        base = self.chao(tela)
        self.ceu.desenhar(tela, tempo, noite, base)
        morros(tela, base, tempo * 0.6, 0.045, 26, MORRO_LONGE)
        for fx, tipo, tamanho in self.arvores:
            self._arvore_pequena(
                tela, round(fx * tela.width), base - 6, tipo, tamanho, tempo
            )
        morros(tela, base, tempo * 1.5, 0.07, 10, MORRO_PERTO)
        for fx, raio in self.arbustos:
            self._arbusto(tela, round(fx * tela.width), base - 3, raio, tempo)

    def desenhar_chao(self, tela: pygame.Surface, tempo: float) -> None:
        topo = self.chao(tela)
        pygame.draw.rect(tela, GRAMA, (0, topo, tela.width, 6))
        pygame.draw.rect(tela, TERRA, (0, topo + 6, tela.width, ALTURA_CHAO))
        for x in range(0, tela.width, 2):
            balanco = round(math.sin(tempo * 2.2 + x * 0.35) * 1.2)
            cor = GRAMA_CLARA if x % 6 == 0 else GRAMA
            pygame.draw.line(
                tela, cor, (x, topo), (x + balanco, topo - 2 - (x * 7) % 3)
            )
        for fx, cor, fase in self.flores:
            x = round(fx * tela.width + math.sin(tempo * 2 + fase) * 0.8)
            pygame.draw.line(tela, GRAMA, (x, topo + 1), (x, topo - 3))
            tela.set_at((x, topo - 4), cor)

    def desenhar_luzes(self, tela: pygame.Surface, tempo: float, noite: float) -> None:
        self.ceu.desenhar_luzes(tela, tempo, noite, self.chao(tela))
        if noite <= 0.05:
            return
        for fx, fy, fase in self.vagalumes:
            x = fx * tela.width + math.sin(tempo * 0.7 + fase) * 6
            y = fy * tela.height + math.cos(tempo * 0.9 + fase) * 3
            brilho = noite * max(0.0, math.sin(tempo * 1.7 + fase))
            tela.set_at(
                (round(x) % tela.width, round(y)),
                misturar((40, 50, 60), VAGALUME, brilho),
            )

    def _arvore_pequena(
        self, tela, x: int, base: int, tipo: str, tamanho: float, tempo: float
    ):
        altura = round(16 * tamanho)
        balanco = round(math.sin(tempo * 1.1 + x * 0.1) * 1)
        pygame.draw.line(tela, TRONCO, (x, base), (x, base - altura // 2))
        if tipo == "pinheiro":
            topo = (x + balanco, base - altura)
            pygame.draw.polygon(
                tela, PINHEIRO, [topo, (x - 5, base - 3), (x + 5, base - 3)]
            )
            return
        pygame.draw.circle(
            tela, COPA, (x + balanco, base - altura + 5), round(5 * tamanho)
        )

    def _arbusto(self, tela, x: int, base: int, raio: int, tempo: float) -> None:
        balanco = round(math.sin(tempo * 1.4 + x) * 0.7)
        pygame.draw.circle(tela, ARBUSTO, (x + balanco, base), raio)
        pygame.draw.circle(
            tela, ARBUSTO_CLARO, (x + balanco - 1, base - 1), max(1, raio - 2)
        )
