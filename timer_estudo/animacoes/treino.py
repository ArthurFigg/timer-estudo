import math
import random

import pygame

from timer_estudo.animacoes import lutador
from timer_estudo.animacoes.arena import Arena
from timer_estudo.animacoes.cores import Cor, escurecer, misturar
from timer_estudo.animacoes.luta import Lutador, Momento, momento
from timer_estudo.animacoes.lutador import Visual

KIMONOS = ((236, 236, 230), (60, 92, 176), (150, 40, 44), (60, 130, 80))
CABELOS = ((26, 22, 30), (110, 70, 40), (60, 60, 70))
AURAS: tuple[tuple[Cor, Cor], tuple[Cor, Cor]] = (
    ((150, 220, 255), (255, 214, 70)),  # azul que doura
    ((230, 150, 255), (255, 110, 90)),  # lilás que esquenta
)
FAISCA, RAJADAS = (255, 250, 200), ((150, 220, 255), (255, 140, 120))
POEIRA, PANELA, VAPOR = (190, 180, 160), (90, 90, 100), (230, 235, 245)
TIGELA = (240, 240, 235)
RASTRO = (0.05, 0.1, 0.15)  # segundos atrás de cada sombra de velocidade
CICLO_JANTAR = 10.0


class CenaTreino:
    """Dois lutadores trocando golpes pela arena do torneio; a aura cresce com a sessão.

    Perto do fim, disparam rajadas que se chocam. Na pausa, sentam e comem juntos.
    """

    nome = "Torneio de artes marciais"

    def __init__(self, semente: int) -> None:
        rng = random.Random(semente)
        kimono_a, kimono_b = rng.sample(KIMONOS, 2)
        self.visuais = (
            Visual(kimono_a, (30, 30, 34), rng.choice(CABELOS), espetado=True),
            Visual(kimono_b, (30, 30, 34), rng.choice(CABELOS), espetado=False),
        )
        self.arena = Arena(semente)

    def desenhar(
        self, tela: pygame.Surface, progresso: float, tempo: float, noite: float
    ) -> None:
        self.arena.desenhar_fundo(tela, tempo, noite)
        self.arena.desenhar_chao(tela, tempo)
        if noite > 0.5:
            self._jantar(tela, tempo)
        else:
            self._luta(tela, tempo, progresso)
        escurecer(tela, noite)
        self.arena.desenhar_luzes(tela, tempo, noite)
        if noite > 0.5:
            self._vapor(
                tela, self._centro(tela)[0] + 38, self._centro(tela)[1] - 12, tempo
            )

    def _centro(self, tela: pygame.Surface) -> tuple[int, int]:
        return tela.width // 2, self.arena.chao(tela)

    def _ponto(self, tela, x: float, altura: float, tremor: float = 0.0):
        cx, chao = self._centro(tela)
        sacode = round(math.sin(x * 7 + altura) * 2 * tremor)
        return round(cx + x) + sacode, round(chao - altura)

    # ---- luta ----

    def _luta(self, tela, tempo: float, progresso: float) -> None:
        agora = momento(tempo, progresso)
        for i, lutador_agora in enumerate((agora.a, agora.b)):
            if progresso > 0.05:
                self._aura(tela, lutador_agora, i, tempo, progresso, agora.tremor)
            if lutador_agora.rapido:
                self._rastro(tela, tempo, progresso, i)
        for i, lutador_agora in enumerate((agora.a, agora.b)):
            self._lutador(tela, lutador_agora, self.visuais[i], agora.tremor)
        self._efeitos(tela, agora, tempo)

    def _lutador(self, tela, estado: Lutador, visual: Visual, tremor: float, alfa=255):
        imagem = lutador.em_pe(visual, estado.membros)
        if not estado.olha_direita:
            imagem = pygame.transform.flip(imagem, True, False)
        pes_x = lutador.PES[0] if estado.olha_direita else imagem.width - lutador.PES[0]
        x, y = self._ponto(tela, estado.x, estado.altura, tremor)
        imagem.set_alpha(alfa)
        tela.blit(imagem, (x - pes_x, y - lutador.PES[1]))

    def _rastro(self, tela, tempo: float, progresso: float, indice: int) -> None:
        """Sombras do lutador em instantes anteriores: dá a sensação de velocidade."""
        for i, atras in enumerate(RASTRO):
            antes = momento(tempo - atras, progresso)
            estado = antes.a if indice == 0 else antes.b
            self._lutador(tela, estado, self.visuais[indice], 0, alfa=110 - i * 30)

    def _aura(self, tela, estado: Lutador, indice: int, tempo, progresso, tremor):
        fraca, forte = AURAS[indice]
        cor = misturar(fraca, forte, (progresso - 0.6) / 0.4)
        largura, altura = 4 + 7 * progresso, 9 + 10 * progresso
        cx, cy = self._ponto(tela, estado.x, estado.altura + 14, tremor)
        pontos = []
        for i in range(14):
            angulo = i / 14 * 2 * math.pi
            chama = 1 + 0.25 * math.sin(tempo * 14 + i * 1.7 + indice)
            sobe = 1.6 if math.sin(angulo) < 0 else 1.0
            pontos.append(
                (
                    cx + math.cos(angulo) * largura * chama,
                    cy + math.sin(angulo) * altura * chama * sobe * 0.6,
                )
            )
        camada = pygame.Surface(tela.size, pygame.SRCALPHA)
        pygame.draw.polygon(camada, (*cor, round(70 + 80 * progresso)), pontos)
        tela.blit(camada, (0, 0))

    def _efeitos(self, tela, agora: Momento, tempo: float) -> None:
        if agora.impacto:
            x, altura, forca = agora.impacto
            self._faisca(tela, self._ponto(tela, x, altura), forca, tempo)
        if agora.poeira is not None:
            self._poeira(tela, self._ponto(tela, agora.poeira, 0), tempo)
        if agora.rajada:
            self._rajadas(tela, agora, tempo)

    def _faisca(self, tela, centro, forca: float, tempo: float) -> None:
        raios = 6 + round(4 * forca)
        for i in range(8):
            angulo = i / 8 * 2 * math.pi + tempo * 3
            ponta = (
                round(centro[0] + math.cos(angulo) * raios),
                round(centro[1] + math.sin(angulo) * raios),
            )
            pygame.draw.line(tela, FAISCA, centro, ponta)
        pygame.draw.circle(tela, (255, 255, 255), centro, 2 + round(forca))

    def _poeira(self, tela, centro, tempo: float) -> None:
        for i in range(6):
            dx = (i - 2.5) * 3 + math.sin(tempo * 10 + i)
            pygame.draw.circle(
                tela, POEIRA, (round(centro[0] + dx), centro[1] - 1 - i % 2), 2
            )

    def _rajadas(self, tela, agora: Momento, tempo: float) -> None:
        """Duas rajadas saem das mãos e se empurram no meio, até o fim da sessão."""
        y = self._ponto(tela, 0, 17)[1]
        empurra = math.sin(tempo * 1.7) * 6
        encontro = self._ponto(tela, empurra, 17)[0]
        inicio_a = self._ponto(tela, agora.a.x + 10, 17)[0]
        inicio_b = self._ponto(tela, agora.b.x - 10, 17)[0]
        grossura = 3 + round(math.sin(tempo * 25))
        for (x1, x2), cor in zip(((inicio_a, encontro), (encontro, inicio_b)), RAJADAS):
            pygame.draw.line(tela, cor, (x1, y), (x2, y), grossura + 2)
            pygame.draw.line(
                tela, (255, 255, 255), (x1, y), (x2, y), max(1, grossura - 2)
            )
        raio = 5 + round(2 * math.sin(tempo * 12))
        pygame.draw.circle(tela, FAISCA, (encontro, y), raio)
        pygame.draw.circle(tela, (255, 255, 255), (encontro, y), raio - 2)

    # ---- jantar na pausa ----

    def _jantar(self, tela, tempo: float) -> None:
        """'a' come sem parar e empilha tigelas; 'b' vai buscar mais no panelão."""
        fase = (tempo % CICLO_JANTAR) / CICLO_JANTAR
        cx, chao = self._centro(tela)
        self._panela(tela, cx + 38, chao)
        pilha = 1 + math.floor(fase * 6)
        for i in range(pilha):
            pygame.draw.rect(tela, TIGELA, (cx - 24, chao - 2 - i * 2, 6, 2))
        mordida_a = 0.5 + 0.5 * math.sin(tempo * 4)
        comendo_a = lutador.sentado_comendo(
            self.visuais[0], mordida_a, mordida_a > 0.85
        )
        tela.blit(comendo_a, (cx - 12 - lutador.PES[0], chao - lutador.PES[1]))
        self._b_buscando_comida(tela, fase, tempo, cx, chao)

    def _b_buscando_comida(self, tela, fase: float, tempo: float, cx: int, chao: int):
        visual = self.visuais[1]
        if fase < 0.4 or fase >= 0.85:  # sentado, virado para o amigo
            mordida = 0.5 + 0.5 * math.sin(tempo * 3 + 1)
            imagem = lutador.sentado_comendo(visual, mordida, mordida > 0.85)
            x, olha_direita = cx + 12, False
        elif fase < 0.55:  # vai até a panela
            imagem = lutador.andando(visual, tempo * 12, com_tigela=False)
            x, olha_direita = cx + 12 + (fase - 0.4) / 0.15 * 20, True
        elif fase < 0.65:  # enche a tigela
            imagem = lutador.andando(visual, 0, com_tigela=fase > 0.6)
            x, olha_direita = cx + 32, True
        else:  # volta com a tigela cheia
            imagem = lutador.andando(visual, tempo * 12, com_tigela=True)
            x, olha_direita = cx + 32 - (fase - 0.65) / 0.2 * 20, False
        if not olha_direita:
            imagem = pygame.transform.flip(imagem, True, False)
        pes = lutador.PES[0] if olha_direita else imagem.width - lutador.PES[0]
        tela.blit(imagem, (round(x) - pes, chao - lutador.PES[1]))

    def _panela(self, tela, x: int, chao: int) -> None:
        pygame.draw.rect(tela, PANELA, (x - 6, chao - 9, 13, 9))
        pygame.draw.rect(tela, (120, 120, 130), (x - 7, chao - 10, 15, 2))
        pygame.draw.line(tela, (60, 40, 30), (x - 4, chao), (x + 5, chao))

    def _vapor(self, tela, x: int, y: int, tempo: float) -> None:
        for i in range(4):
            fase = (tempo * 0.6 + i / 4) % 1
            ponto = (
                round(x + i * 2 - 3 + math.sin(fase * 6 + i) * 1.2),
                round(y - fase * 12),
            )
            tela.set_at(ponto, misturar(VAPOR, (40, 44, 80), fase))
