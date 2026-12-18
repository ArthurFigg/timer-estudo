import logging
import random
import threading
from pathlib import Path

import pygame

from timer_estudo import repositorio
from timer_estudo.animacoes import Cena, Transicao, criar, resolucao_cena
from timer_estudo.excecoes import AnimacaoDesconhecida, SemSaldoDePausa
from timer_estudo.interface.tela_config import TelaConfig
from timer_estudo.interface.tela_fim import TelaFim
from timer_estudo.interface.tela_sessao import TelaSessao
from timer_estudo.sessao import Evento, Modo, Sessao
from timer_estudo.som import bip

log = logging.getLogger(__name__)

QUADROS_POR_SEGUNDO = 30  # pixel art anda de pixel em pixel: 30 já fica liso
TAMANHO_INICIAL = (320, 220)
MINIMO_CONFIG, MINIMO_SESSAO = (250, 180), (150, 90)


class App:
    def __init__(
        self, janela: pygame.Window, caminho: Path = repositorio.CAMINHO_PADRAO
    ) -> None:
        self.janela, self.caminho = janela, caminho
        self.sessao = repositorio.carregar(caminho)
        if self.sessao and self.sessao.modo is Modo.FIM:
            self.sessao = None
        self.tempo = 0.0
        self.rodando = True
        self.mouse_dentro = True
        self.noite = Transicao(2.5, 1.0 if self._em_pausa() else 0.0)
        self.controles_visiveis = Transicao(0.2, 1.0)
        self._cenas: dict[tuple[str, int], Cena] = {}
        self.config, self.tela_sessao, self.fim = (
            TelaConfig(self),
            TelaSessao(self),
            TelaFim(self),
        )
        self.definir_topo(True)

    def _em_pausa(self) -> bool:
        return self.sessao is not None and self.sessao.modo is Modo.PAUSA

    @property
    def tela(self):
        if self.sessao is None:
            return self.config
        return self.fim if self.sessao.modo is Modo.FIM else self.tela_sessao

    def passo(self, eventos: list[pygame.event.Event], dt: float) -> None:
        self.tempo += dt
        for evento in eventos:
            self._tratar(evento)
        if self.sessao and self.sessao.modo is not Modo.FIM:
            self._reagir(self.sessao.atualizar())
        self.noite.avancar(1.0 if self._em_pausa() else 0.0, dt)
        self.controles_visiveis.avancar(1.0 if self.mouse_dentro else 0.0, dt)
        minimo = MINIMO_SESSAO if self.tela is self.tela_sessao else MINIMO_CONFIG
        self.janela.minimum_size = minimo

    def _tratar(self, evento: pygame.event.Event) -> None:
        if evento.type in (pygame.QUIT, pygame.WINDOWCLOSE):
            self.fechar()
        elif evento.type == pygame.WINDOWENTER:
            self.mouse_dentro = True
        elif evento.type == pygame.WINDOWLEAVE:
            self.mouse_dentro = False
        else:
            self.tela.tratar(evento)

    def _reagir(self, evento: Evento) -> None:
        if evento is Evento.NADA:
            return
        repositorio.salvar(self.sessao, self.caminho)
        self.janela.restore()
        vezes = 3 if evento is Evento.CONCLUIDA else 2
        # o bip trava por meio segundo; numa thread, a animação não engasga
        threading.Thread(target=bip, args=(vezes,), daemon=True).start()

    def desenhar(self) -> None:
        superficie = self.janela.get_surface()
        self.tela.desenhar(superficie)
        self.janela.flip()

    def desenhar_cena(
        self,
        tela: pygame.Surface,
        chave: str,
        semente: int,
        progresso: float,
        noite: float,
    ) -> None:
        pequena = pygame.Surface(resolucao_cena(*tela.size))
        self._cena(chave, semente).desenhar(pequena, progresso, self.tempo, noite)
        # escala sem suavizar: cada pixel da cena vira um bloco nítido
        tela.blit(pygame.transform.scale(pequena, tela.size), (0, 0))

    def _cena(self, chave: str, semente: int) -> Cena:
        if (chave, semente) not in self._cenas:
            try:
                self._cenas[(chave, semente)] = criar(chave, semente)
            except AnimacaoDesconhecida:
                log.warning("Animação '%s' sumiu do catálogo; usando a árvore.", chave)
                self._cenas[(chave, semente)] = criar("arvore", semente)
        return self._cenas[(chave, semente)]

    def comecar(self, estudo_min: int, pausa_min: int, animacao: str) -> None:
        self.sessao = Sessao(
            meta=estudo_min * 60,
            limite_pausa=pausa_min * 60,
            animacao=animacao,
            semente=random.randrange(1_000_000),
        )
        repositorio.salvar(self.sessao, self.caminho)

    def alternar(self) -> None:
        if self.sessao is None or self.sessao.modo is Modo.FIM:
            return
        try:
            if self.sessao.modo is Modo.ESTUDO:
                self.sessao.pausar()
            else:
                self.sessao.voltar()
        except SemSaldoDePausa:
            return
        repositorio.salvar(self.sessao, self.caminho)

    def nova(self) -> None:
        self.sessao = None
        repositorio.apagar(self.caminho)
        self.janela.title = "Timer de estudo"
        self._garantir_tamanho(MINIMO_CONFIG)

    def _garantir_tamanho(self, minimo: tuple[int, int]) -> None:
        largura, altura = self.janela.size
        self.janela.size = (max(largura, minimo[0]), max(altura, minimo[1]))

    def definir_topo(self, ligado: bool) -> None:
        self.janela.always_on_top = ligado

    def fechar(self) -> None:
        if self.sessao:
            repositorio.salvar(self.sessao, self.caminho)
        self.rodando = False


def iniciar() -> None:
    logging.basicConfig(level=logging.INFO)
    pygame.init()
    janela = pygame.Window("Timer de estudo", TAMANHO_INICIAL, resizable=True)
    app = App(janela)
    relogio = pygame.time.Clock()
    while app.rodando:
        dt = relogio.tick(QUADROS_POR_SEGUNDO) / 1000
        app.passo(pygame.event.get(), dt)
        if app.rodando:
            app.desenhar()
    pygame.quit()
