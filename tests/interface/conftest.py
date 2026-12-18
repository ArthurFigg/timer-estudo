import pygame
import pytest

from timer_estudo.interface.app import App


@pytest.fixture(scope="session", autouse=True)
def pygame_iniciado():
    pygame.init()
    yield
    pygame.quit()


@pytest.fixture
def janela():
    janela = pygame.Window("teste", (320, 220), resizable=True)
    yield janela
    janela.destroy()


@pytest.fixture
def app(janela, tmp_path):
    return App(janela, tmp_path / "sessao.json")


def clique(pos, botao=1):
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=botao)


def tecla(codigo, texto=""):
    return pygame.event.Event(pygame.KEYDOWN, key=codigo, unicode=texto)
