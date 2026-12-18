import math
import random

import pygame

from timer_estudo.animacoes.cores import Cor, gradiente, misturar

CEU_DIA: tuple[Cor, Cor] = ((104, 168, 222), (196, 226, 240))
NUVEM, SOL, LUA = (246, 248, 252), (255, 226, 140), (236, 238, 210)


class Ceu:
    """Céu comum às cenas: degradê, sol que se põe na pausa, nuvens, lua e estrelas."""

    def __init__(self, semente: int, cores: tuple[Cor, Cor] = CEU_DIA) -> None:
        rng = random.Random(semente)
        self.topo, self.horizonte = cores
        self.nuvens = [
            (
                rng.uniform(0, 400),
                rng.uniform(8, 36),
                rng.uniform(1.5, 4),
                rng.randint(3, 6),
            )
            for _ in range(5)
        ]
        self.estrelas = [
            (rng.uniform(0, 1), rng.uniform(0, 0.8), rng.uniform(0, 6.3))
            for _ in range(40)
        ]

    def desenhar(
        self, tela: pygame.Surface, tempo: float, noite: float, ate: int
    ) -> None:
        gradiente(tela, self.topo, self.horizonte, ate)
        sol = (tela.width - 40, round(18 + noite * 95))  # na pausa, o sol se põe
        pygame.draw.circle(tela, SOL, sol, 7)
        for x, y, velocidade, tamanho in self.nuvens:
            posicao = (x + tempo * velocidade) % (tela.width + 40) - 20
            for dx, dy, raio in (
                (0, 0, tamanho),
                (tamanho, -2, tamanho + 1),
                (tamanho * 2, 0, tamanho),
            ):
                pygame.draw.circle(
                    tela, NUVEM, (round(posicao + dx), round(y + dy)), raio
                )

    def desenhar_luzes(
        self, tela: pygame.Surface, tempo: float, noite: float, ate: int
    ) -> None:
        """Lua e estrelas: vêm depois do véu da noite, por isso brilham."""
        if noite <= 0.05:
            return
        pygame.draw.circle(
            tela, misturar(self.topo, LUA, noite), (tela.width - 22, 18), 6
        )
        for fx, fy, fase in self.estrelas:
            brilho = noite * (0.55 + 0.45 * math.sin(tempo * 2 + fase))
            ponto = (round(fx * tela.width), round(fy * ate))
            tela.set_at(ponto, misturar((30, 34, 70), (255, 255, 230), brilho))


def morros(
    tela: pygame.Surface, base: int, desvio: float, onda: float, altura: int, cor: Cor
) -> None:
    """Faixa de morros ondulados; `desvio` crescendo com o tempo faz a faixa andar."""
    pontos = [(0, base)]
    for x in range(0, tela.width + 4, 4):
        y = base - altura * (0.6 + 0.4 * math.sin((x + desvio) * onda))
        pontos.append((x, round(y)))
    pontos.append((tela.width, base))
    pygame.draw.polygon(tela, cor, pontos)
