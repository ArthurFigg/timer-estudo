from collections.abc import Callable
from dataclasses import dataclass, field

import pygame

from timer_estudo.interface.texto import BRANCO, CINZA, ESCURO, escrever

Cor = tuple[int, int, int]


def _clique_esquerdo(evento: pygame.event.Event) -> bool:
    return evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1


@dataclass
class Botao:
    texto: str
    acao: Callable[[], None]
    cor: Cor
    ativo: bool = True
    area: pygame.Rect = field(default_factory=lambda: pygame.Rect(0, 0, 0, 0))

    def tratar(self, evento: pygame.event.Event) -> bool:
        if not (self.ativo and _clique_esquerdo(evento)):
            return False
        if not self.area.collidepoint(evento.pos):
            return False
        self.acao()
        return True

    def desenhar(self, tela: pygame.Surface, tamanho: int) -> None:
        cor = self.cor if self.ativo else CINZA
        if self.ativo and self.area.collidepoint(pygame.mouse.get_pos()):
            cor = tuple(min(255, c + 30) for c in cor)
        raio = max(3, self.area.height // 4)
        pygame.draw.rect(tela, cor, self.area, border_radius=raio)
        escrever(
            tela, self.texto, tamanho, self.area.center, negrito=True, ancora="center"
        )


@dataclass
class CampoNumero:
    """Número com − e +; aceita roda do mouse e digitar depois de clicar no meio."""

    valor: int
    minimo: int
    maximo: int
    passo: int = 5
    focado: bool = False
    area: pygame.Rect = field(default_factory=lambda: pygame.Rect(0, 0, 0, 0))

    def definir(self, valor: int) -> None:
        self.valor = max(self.minimo, min(self.maximo, valor))

    def tratar(self, evento: pygame.event.Event) -> bool:
        if evento.type == pygame.MOUSEWHEEL and self.area.collidepoint(
            pygame.mouse.get_pos()
        ):
            self.definir(self.valor + self.passo * evento.y)
            return True
        if _clique_esquerdo(evento):
            return self._clicar(evento.pos)
        if evento.type == pygame.KEYDOWN and self.focado:
            return self._digitar(evento)
        return False

    def _clicar(self, pos: tuple[int, int]) -> bool:
        self.focado = False
        if not self.area.collidepoint(pos):
            return False
        terco = self.area.width / 3
        if pos[0] < self.area.x + terco:
            self.definir(self.valor - self.passo)
        elif pos[0] > self.area.right - terco:
            self.definir(self.valor + self.passo)
        else:
            self.focado = True
        return True

    def _digitar(self, evento: pygame.event.Event) -> bool:
        if evento.key == pygame.K_BACKSPACE:
            self.valor //= 10
            return True
        if evento.unicode.isdigit():
            self.valor = min(self.maximo, self.valor * 10 + int(evento.unicode))
            return True
        if evento.key in (pygame.K_RETURN, pygame.K_TAB, pygame.K_ESCAPE):
            self.focado = False
            self.definir(self.valor)
            return True
        return False

    def desenhar(self, tela: pygame.Surface, tamanho: int) -> None:
        raio = max(3, self.area.height // 4)
        pygame.draw.rect(tela, BRANCO, self.area, border_radius=raio)
        if self.focado:
            pygame.draw.rect(tela, (228, 0, 43), self.area, 2, border_radius=raio)
        meio_y = self.area.centery
        escrever(
            tela,
            "−",
            tamanho,
            (self.area.x + tamanho // 2, meio_y),
            ESCURO,
            True,
            "midleft",
        )
        escrever(
            tela,
            "+",
            tamanho,
            (self.area.right - tamanho // 2, meio_y),
            ESCURO,
            True,
            "midright",
        )
        escrever(
            tela, str(self.valor), tamanho, self.area.center, ESCURO, True, "center"
        )


@dataclass
class Chave:
    """Liga/desliga com texto ao lado (ex.: sempre por cima)."""

    texto: str
    ligada: bool
    ao_mudar: Callable[[bool], None]
    area: pygame.Rect = field(default_factory=lambda: pygame.Rect(0, 0, 0, 0))

    def tratar(self, evento: pygame.event.Event) -> bool:
        if not (_clique_esquerdo(evento) and self.area.collidepoint(evento.pos)):
            return False
        self.ligada = not self.ligada
        self.ao_mudar(self.ligada)
        return True

    def desenhar(self, tela: pygame.Surface, tamanho: int) -> None:
        lado = self.area.height
        trilho = pygame.Rect(self.area.x, self.area.y, lado * 2, lado)
        pygame.draw.rect(
            tela,
            (228, 0, 43) if self.ligada else CINZA,
            trilho,
            border_radius=lado // 2,
        )
        bolinha_x = trilho.right - lado // 2 if self.ligada else trilho.x + lado // 2
        pygame.draw.circle(tela, BRANCO, (bolinha_x, trilho.centery), lado // 2 - 2)
        escrever(
            tela,
            self.texto,
            tamanho,
            (trilho.right + lado // 2, trilho.centery),
            ancora="midleft",
        )
