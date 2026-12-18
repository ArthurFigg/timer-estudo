from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from timer_estudo.animacoes import nomes
from timer_estudo.interface.controles import Botao, CampoNumero, Chave
from timer_estudo.interface.texto import (
    ESCURO,
    VERMELHO,
    escrever,
    painel,
    tamanho_letra,
)

if TYPE_CHECKING:
    from timer_estudo.interface.app import App


class TelaConfig:
    """Nova sessão: minutos de estudo e de pausa, animação e sempre por cima."""

    def __init__(self, app: App) -> None:
        self.app = app
        self.chaves = list(nomes())
        self.escolhida = 0
        self.estudo = CampoNumero(90, 1, 720)
        self.pausa = CampoNumero(15, 0, 240)
        self.anterior = Botao("<", lambda: self._trocar(-1), ESCURO)
        self.proxima = Botao(">", lambda: self._trocar(1), ESCURO)
        self.topo = Chave("Sempre por cima", True, app.definir_topo)
        self.comecar = Botao("Começar a estudar", self._comecar, VERMELHO)

    @property
    def animacao(self) -> str:
        return self.chaves[self.escolhida]

    def _trocar(self, direcao: int) -> None:
        self.escolhida = (self.escolhida + direcao) % len(self.chaves)

    def _comecar(self) -> None:
        self.app.comecar(self.estudo.valor, self.pausa.valor, self.animacao)

    def _controles(self) -> list:
        return [
            self.estudo,
            self.pausa,
            self.anterior,
            self.proxima,
            self.topo,
            self.comecar,
        ]

    def tratar(self, evento: pygame.event.Event) -> None:
        enter = evento.type == pygame.KEYDOWN and evento.key == pygame.K_RETURN
        if enter and not (self.estudo.focado or self.pausa.focado):
            self._comecar()
            return
        for controle in self._controles():
            controle.tratar(evento)

    def desenhar(self, tela: pygame.Surface) -> None:
        self.app.desenhar_cena(tela, self.animacao, 7, progresso=1.0, noite=0.0)
        letra = tamanho_letra(tela.height, 0.065, 11, 20)
        linha = round(letra * 2.1)
        area = pygame.Rect(0, 0, min(tela.width - 12, letra * 21), linha * 6 + letra)
        area.center = (tela.width // 2, tela.height // 2)
        painel(tela, area, 175)
        self._posicionar(area, letra, linha)
        self._escrever_rotulos(tela, area, letra, linha)
        for controle in self._controles():
            controle.desenhar(tela, letra)

    def _posicionar(self, area: pygame.Rect, letra: int, linha: int) -> None:
        x, y0, largura = area.x + letra, area.y + letra // 2, area.width - 2 * letra
        altura = linha - letra // 2
        campo_largura = letra * 6

        def caixa(i: int, dx: int, w: int) -> pygame.Rect:
            return pygame.Rect(x + dx, y0 + i * linha, w, altura)

        self.estudo.area = caixa(1, largura - campo_largura, campo_largura)
        self.pausa.area = caixa(2, largura - campo_largura, campo_largura)
        self.anterior.area = caixa(3, 0, altura)
        self.proxima.area = caixa(3, largura - altura, altura)
        self.topo.area = caixa(4, 0, altura - 4).move(0, 2)
        self.comecar.area = caixa(5, 0, largura)

    def _escrever_rotulos(
        self, tela, area: pygame.Rect, letra: int, linha: int
    ) -> None:
        x, y0 = area.x + letra, area.y + letra // 2 + (linha - letra // 2) // 2
        escrever(
            tela,
            "Nova sessão",
            round(letra * 1.2),
            (x, y0),
            negrito=True,
            ancora="midleft",
        )
        escrever(tela, "Estudo (min)", letra, (x, y0 + linha), ancora="midleft")
        escrever(tela, "Pausa (min)", letra, (x, y0 + 2 * linha), ancora="midleft")
        nome = nomes()[self.animacao]
        escrever(
            tela,
            nome,
            letra,
            (area.centerx, y0 + 3 * linha),
            negrito=True,
            ancora="center",
        )
