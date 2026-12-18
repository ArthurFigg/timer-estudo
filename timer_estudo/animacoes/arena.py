import math
import random

import pygame

from timer_estudo.animacoes.ceu import Ceu, morros
from timer_estudo.animacoes.cores import misturar

PEDRA, PEDRA_ESCURA, JUNTA = (214, 208, 190), (168, 160, 142), (140, 132, 116)
MURO, TELHADO, PAREDE = (196, 120, 80), (186, 60, 50), (238, 226, 200)
PALMEIRA, PALMA, MONTANHA = (130, 96, 60), (60, 140, 70), (150, 180, 190)
TORCIDA = (
    (230, 90, 80),
    (80, 120, 220),
    (250, 210, 80),
    (90, 180, 110),
    (240, 240, 240),
)
BANDEIRA, LANTERNA = (230, 60, 60), (255, 190, 90)
ALTURA_ARENA, ALTURA_TOPO = 24, 8


class Arena:
    """Fundo do treino: arena de torneio, torcida pulando, templo e palmeiras."""

    def __init__(self, semente: int) -> None:
        rng = random.Random(semente)
        self.ceu = Ceu(semente)
        self.torcida = [
            (rng.choice(TORCIDA), rng.uniform(0, 6.3), rng.uniform(3, 6))
            for _ in range(90)
        ]

    def chao(self, tela: pygame.Surface) -> int:
        return tela.height - ALTURA_ARENA + 3  # pés pisam no meio do topo da arena

    def _linha_arena(self, tela: pygame.Surface) -> int:
        return tela.height - ALTURA_ARENA

    def desenhar_fundo(self, tela: pygame.Surface, tempo: float, noite: float) -> None:
        arena = self._linha_arena(tela)
        horizonte = arena - 16
        self.ceu.desenhar(tela, tempo, noite, horizonte)
        morros(tela, horizonte, tempo * 0.3, 0.03, 18, MONTANHA)
        self._templo(tela, tela.width - 34, horizonte)
        for x in (10, tela.width - 10):
            self._palmeira(tela, x, horizonte + 4, tempo)
        self._arquibancada(tela, horizonte, arena, tempo)

    def _templo(self, tela, x: int, base: int) -> None:
        pygame.draw.rect(tela, PAREDE, (x - 10, base - 12, 20, 12))
        pygame.draw.rect(tela, MURO, (x - 2, base - 6, 4, 6))  # porta
        pygame.draw.polygon(
            tela,
            TELHADO,
            [
                (x - 15, base - 12),
                (x + 15, base - 12),
                (x + 9, base - 17),
                (x - 9, base - 17),
            ],
        )
        pygame.draw.rect(tela, PAREDE, (x - 6, base - 22, 12, 5))
        pygame.draw.polygon(
            tela,
            TELHADO,
            [
                (x - 10, base - 22),
                (x + 10, base - 22),
                (x + 5, base - 27),
                (x - 5, base - 27),
            ],
        )

    def _palmeira(self, tela, x: int, base: int, tempo: float) -> None:
        balanco = math.sin(tempo * 1.2 + x) * 1.5
        topo = (round(x + balanco), base - 26)
        pygame.draw.line(tela, PALMEIRA, (x, base), topo, 2)
        for angulo in (-2.6, -2.0, -1.2, -0.5, 0.1):
            a = angulo + math.sin(tempo * 1.5 + angulo) * 0.08
            ponta = (
                round(topo[0] + math.cos(a) * 9),
                round(topo[1] + math.sin(a) * 5 + 4),
            )
            pygame.draw.line(tela, PALMA, topo, ponta, 2)

    def _arquibancada(self, tela, topo: int, base: int, tempo: float) -> None:
        pygame.draw.rect(tela, MURO, (0, topo, tela.width, base - topo))
        passo = max(2, tela.width // 45)
        for i, (cor, fase, velocidade) in enumerate(self.torcida):
            x = (i * passo) % tela.width + (i // 45)
            fileira = i // 45
            pulo = round(max(0.0, math.sin(tempo * velocidade + fase)) * 1.5)
            tela.set_at((x, topo + 3 + fileira * 4 - pulo), cor)
            tela.set_at((x, topo + 4 + fileira * 4 - pulo), cor)
        for x in range(8, tela.width, 40):
            onda = round(math.sin(tempo * 4 + x) * 1)
            pygame.draw.line(tela, PALMEIRA, (x, topo), (x, topo - 9))
            pygame.draw.polygon(
                tela,
                BANDEIRA,
                [(x + 1, topo - 9), (x + 6, topo - 7 + onda), (x + 1, topo - 5)],
            )

    def desenhar_chao(self, tela: pygame.Surface, tempo: float) -> None:
        topo = self._linha_arena(tela)
        pygame.draw.rect(tela, PEDRA, (0, topo, tela.width, ALTURA_TOPO))
        pygame.draw.rect(
            tela, PEDRA_ESCURA, (0, topo + ALTURA_TOPO, tela.width, ALTURA_ARENA)
        )
        for x in range(0, tela.width, 12):
            pygame.draw.line(tela, JUNTA, (x, topo), (x - 4, topo + ALTURA_TOPO))
            pygame.draw.line(
                tela, JUNTA, (x + 6, topo + ALTURA_TOPO), (x + 6, tela.height)
            )
        pygame.draw.line(
            tela, JUNTA, (0, topo + ALTURA_TOPO), (tela.width, topo + ALTURA_TOPO)
        )
        for y in range(topo + ALTURA_TOPO + 5, tela.height, 5):
            pygame.draw.line(tela, JUNTA, (0, y), (tela.width, y))

    def desenhar_luzes(self, tela: pygame.Surface, tempo: float, noite: float) -> None:
        topo = self._linha_arena(tela)
        self.ceu.desenhar_luzes(tela, tempo, noite, topo - 16)
        if noite <= 0.05:
            return
        for x in (22, tela.width - 22):  # lanternas acesas nos cantos da arena
            tremor = 0.85 + 0.15 * math.sin(tempo * 9 + x)
            pygame.draw.line(tela, (60, 50, 50), (x, topo), (x, topo - 10))
            pygame.draw.rect(
                tela,
                misturar((60, 50, 50), LANTERNA, noite * tremor),
                (x - 1, topo - 13, 3, 3),
            )
