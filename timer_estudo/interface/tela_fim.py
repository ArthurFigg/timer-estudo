from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from timer_estudo.formatadores import contar_pausas, formatar
from timer_estudo.interface.controles import Botao
from timer_estudo.interface.texto import VERMELHO, barra_de_baixo, etiqueta, sobrepor

if TYPE_CHECKING:
    from timer_estudo.interface.app import App


class TelaFim:
    """A animação terminada à mostra; resumo e botão aparecem com o mouse por cima."""

    def __init__(self, app: App) -> None:
        self.app = app
        self.nova = Botao("Nova sessão", app.nova, VERMELHO)

    def tratar(self, evento: pygame.event.Event) -> None:
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_RETURN:
            self.app.nova()
            return
        if self.app.controles_visiveis.valor >= 0.5:
            self.nova.tratar(evento)

    def desenhar(self, tela: pygame.Surface) -> None:
        sessao = self.app.sessao
        self.app.desenhar_cena(tela, sessao.animacao, sessao.semente, 1.0, 0.0)
        etiqueta(tela, "Concluída")
        sobrepor(tela, self.app.controles_visiveis.valor, self._controles)
        self.app.janela.title = "Sessão concluída"

    def _controles(self, tela: pygame.Surface) -> None:
        sessao = self.app.sessao
        info = (
            f"Estudado {formatar(sessao.estudado)} · pausa usada "
            f"{formatar(sessao.pausa_usada)} · {contar_pausas(len(sessao.pausas))}"
        )
        barra, letra = barra_de_baixo(tela, info)
        altura = round(letra * 2.1)
        y = barra.bottom - altura - letra // 2 - 2
        self.nova.area = pygame.Rect(
            barra.x + letra, y, barra.width - 2 * letra, altura
        )
        self.nova.desenhar(tela, letra)
