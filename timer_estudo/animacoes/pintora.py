import math
import random

import pygame

from timer_estudo.animacoes.boneco import Visual, braco, cabeca, sentado
from timer_estudo.animacoes.cores import Cor, escurecer, misturar
from timer_estudo.animacoes.lago import Lago

MADEIRA, TELA_CRUA, ZZZ = (126, 88, 58), (244, 240, 228), (236, 240, 255)
LARGURA_QUADRO, ALTURA_QUADRO, BLOCO = 38, 28, 2
CABELOS = ((60, 40, 30), (180, 90, 50), (30, 30, 40), (220, 190, 120))
ROUPAS = ((70, 110, 180), (200, 80, 90), (90, 150, 110), (230, 180, 70))
CEUS = (((90, 150, 220), (190, 225, 245)), ((240, 130, 90), (250, 210, 140)))
MONTANHAS = ((80, 110, 140), (110, 90, 130), (70, 120, 90))


def _pintura(
    rng: random.Random, ceu: tuple[Cor, Cor], montanha: Cor
) -> list[list[Cor]]:
    """A imagem que vai aparecer no quadro: a mesma vista do lago atrás dela."""
    topo, horizonte = ceu
    agua = misturar((50, 96, 156), topo, 0.2)
    fase, sol_x = rng.uniform(0, 6.3), rng.randint(6, LARGURA_QUADRO - 6)
    imagem = []
    for y in range(ALTURA_QUADRO):
        linha = []
        for x in range(LARGURA_QUADRO):
            cume = 14 - 5 * abs(math.sin(x * 0.16 + fase))
            if y >= 19:
                cor = misturar(agua, horizonte, 0.25 if (x + y) % 5 == 0 else 0)
            elif y >= cume:
                cor = misturar(montanha, (40, 50, 60), (y - cume) / 10)
            elif (x - sol_x) ** 2 + (y - 5) ** 2 <= 6:
                cor = (255, 230, 150)
            else:
                cor = misturar(topo, horizonte, y / 15)
            linha.append(cor)
        imagem.append(linha)
    return imagem


def _ordem_pinceladas(rng: random.Random) -> list[tuple[int, int]]:
    """Blocos do quadro em ordem: do céu para o chão, o fundo antes, como um pintor."""
    blocos = [
        (x, y)
        for y in range(0, ALTURA_QUADRO, BLOCO)
        for x in range(0, LARGURA_QUADRO, BLOCO)
    ]
    return sorted(blocos, key=lambda b: b[1] + rng.uniform(0, 6))


class CenaPintora:
    """Uma pessoa pinta um quadro ao ar livre; na pausa anoitece e ela cochila."""

    nome = "Pessoa pintando"

    def __init__(self, semente: int) -> None:
        rng = random.Random(semente)
        self.visual = Visual(rng.choice(CABELOS), rng.choice(ROUPAS), (60, 60, 80))
        ceu, montanha = rng.choice(CEUS), rng.choice(MONTANHAS)
        self.pintura = _pintura(rng, ceu, montanha)
        self.pinceladas = _ordem_pinceladas(rng)
        self.paisagem = Lago(semente, ceu, montanha)

    def desenhar(
        self, tela: pygame.Surface, progresso: float, tempo: float, noite: float
    ) -> None:
        self.paisagem.desenhar_fundo(tela, tempo, noite)
        chao = self.paisagem.chao(tela)
        quadro = pygame.Rect(
            tela.width // 2 - 8, chao - 48, LARGURA_QUADRO, ALTURA_QUADRO
        )
        feitas = min(len(self.pinceladas), math.floor(progresso * len(self.pinceladas)))
        self._cavalete(tela, quadro, chao, feitas)
        self.paisagem.desenhar_chao(tela, tempo)
        dormindo = noite > 0.5
        self._pessoa(tela, quadro, chao, feitas, tempo, dormindo)
        escurecer(tela, noite)
        self.paisagem.desenhar_luzes(tela, tempo, noite)
        if dormindo:
            self._zzz(tela, quadro.x - 16, chao - 30, tempo)

    def _cavalete(self, tela, quadro: pygame.Rect, chao: int, feitas: int) -> None:
        pygame.draw.line(
            tela, MADEIRA, (quadro.x + 4, quadro.bottom), (quadro.x, chao), 2
        )
        pygame.draw.line(
            tela, MADEIRA, (quadro.right - 4, quadro.bottom), (quadro.right, chao), 2
        )
        pygame.draw.rect(tela, MADEIRA, quadro.inflate(4, 4))
        pygame.draw.rect(tela, TELA_CRUA, quadro)
        for x, y in self.pinceladas[:feitas]:
            pygame.draw.rect(
                tela, self.pintura[y][x], (quadro.x + x, quadro.y + y, BLOCO, BLOCO)
            )

    def _pessoa(self, tela, quadro, chao, feitas, tempo, dormindo: bool) -> None:
        x = quadro.x - 15
        ombro = sentado(tela, x, chao, self.visual)
        queda = 2 if dormindo else 0
        cabeca(tela, x, chao - 26 + queda, self.visual, olhos_fechados=dormindo)
        if dormindo:
            braco(tela, ombro, math.pi / 2 - 0.3, 7, self.visual.roupa)
            return
        alvo = self._ponta_do_pincel(quadro, feitas, tempo)
        angulo = math.atan2(alvo[1] - ombro[1], alvo[0] - ombro[0])
        mao = braco(tela, ombro, angulo, 8, self.visual.roupa)
        # o pincel aponta para a pincelada da vez; alcance curto, como um braço real
        ponta = (
            round(mao[0] + math.cos(angulo) * 5),
            round(mao[1] + math.sin(angulo) * 5),
        )
        pygame.draw.line(tela, MADEIRA, mao, ponta)
        tela.set_at(ponta, self._tinta(feitas))

    def _ponta_do_pincel(self, quadro: pygame.Rect, feitas: int, tempo: float):
        if feitas == 0 or feitas >= len(self.pinceladas):
            return quadro.x + 2, quadro.centery
        x, y = self.pinceladas[feitas - 1]
        vai_e_vem = round(math.sin(tempo * 7) * 1.5)
        return quadro.x + x + 1 + vai_e_vem, quadro.y + y + 1

    def _tinta(self, feitas: int) -> Cor:
        if feitas == 0:
            return MADEIRA
        x, y = self.pinceladas[min(feitas, len(self.pinceladas)) - 1]
        return self.pintura[y][x]

    def _zzz(self, tela: pygame.Surface, x: int, y: int, tempo: float) -> None:
        """Três 'z' que sobem e somem, em ciclo."""
        for i in range(3):
            fase = (tempo * 0.5 + i / 3) % 1
            zx, zy = round(x + fase * 6 + i), round(y - fase * 14)
            cor = misturar(ZZZ, (40, 44, 80), fase)
            pygame.draw.line(tela, cor, (zx, zy), (zx + 2, zy))
            pygame.draw.line(tela, cor, (zx + 2, zy), (zx, zy + 2))
            pygame.draw.line(tela, cor, (zx, zy + 2), (zx + 2, zy + 2))
