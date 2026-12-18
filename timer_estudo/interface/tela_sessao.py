from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from timer_estudo.formatadores import contar_pausas, formatar
from timer_estudo.interface.controles import Botao
from timer_estudo.interface.texto import (
    BRANCO,
    CINZA,
    VERDE,
    VERMELHO,
    barra_de_baixo,
    etiqueta,
    sobrepor,
)
from timer_estudo.sessao import Modo

if TYPE_CHECKING:
    from timer_estudo.interface.app import App

TEMPO_CONFIRMAR = 3.0  # segundos para o segundo clique em "Encerrar"
ROSA_PAUSA = (255, 120, 135)


class TelaSessao:
    """Animação ocupando a janela, com o tempo num canto.

    Os botões só aparecem com o mouse por cima da janela, como num miniplayer.
    """

    def __init__(self, app: App) -> None:
        self.app = app
        self.alternar = Botao("Pausar", app.alternar, VERMELHO)
        self.encerrar = Botao("Encerrar", self._encerrar, CINZA)
        self.confirmar_ate = 0.0

    def _encerrar(self) -> None:
        if self.app.tempo < self.confirmar_ate:
            self.confirmar_ate = 0.0
            self.app.nova()
            return
        self.confirmar_ate = self.app.tempo + TEMPO_CONFIRMAR

    def tratar(self, evento: pygame.event.Event) -> None:
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_SPACE:
            self.app.alternar()
            return
        if self.app.controles_visiveis.valor < 0.5:
            return
        self.alternar.tratar(evento) or self.encerrar.tratar(evento)

    def desenhar(self, tela: pygame.Surface) -> None:
        sessao = self.app.sessao
        pausa = sessao.modo is Modo.PAUSA
        self.app.desenhar_cena(
            tela,
            sessao.animacao,
            sessao.semente,
            sessao.progresso,
            self.app.noite.valor,
        )
        tempo = formatar(sessao.saldo_pausa if pausa else sessao.restante)
        etiqueta(tela, tempo, ROSA_PAUSA if pausa else BRANCO)
        sobrepor(
            tela, self.app.controles_visiveis.valor, lambda c: self._controles(c, pausa)
        )
        self.app.janela.title = f"{tempo} · {'Pausa' if pausa else 'Estudo'}"

    def _controles(self, tela: pygame.Surface, pausa: bool) -> None:
        sessao = self.app.sessao
        info = (
            f"Estudo {formatar(sessao.estudado)} de {formatar(sessao.meta)} · "
            f"pausa {formatar(sessao.saldo_pausa)} · "
            f"{contar_pausas(len(sessao.pausas))}"
        )
        barra, letra = barra_de_baixo(tela, info)
        altura = round(letra * 2.1)
        y = barra.bottom - altura - letra // 2 - 2
        largura_encerrar = letra * 7
        self.encerrar.area = pygame.Rect(
            barra.right - letra - largura_encerrar, y, largura_encerrar, altura
        )
        self.alternar.area = pygame.Rect(
            barra.x + letra, y, self.encerrar.area.x - barra.x - letra * 2, altura
        )
        self._estado_botoes(pausa)
        self.alternar.desenhar(tela, letra)
        self.encerrar.desenhar(tela, letra)

    def _estado_botoes(self, pausa: bool) -> None:
        confirmando = self.app.tempo < self.confirmar_ate
        self.encerrar.texto = "Confirmar?" if confirmando else "Encerrar"
        self.encerrar.cor = VERMELHO if confirmando else CINZA
        self.alternar.ativo = True
        if pausa:
            self.alternar.texto, self.alternar.cor = "Voltar a estudar", VERDE
        elif self.app.sessao.saldo_pausa <= 0:
            self.alternar.texto, self.alternar.ativo = "Sem saldo de pausa", False
        else:
            self.alternar.texto, self.alternar.cor = "Pausar", VERMELHO
