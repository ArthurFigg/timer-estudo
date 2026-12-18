import pygame

from timer_estudo.animacoes.pintora import TELA_CRUA, CenaPintora


def tela_crua(progresso):
    tela = pygame.Surface((160, 120))
    CenaPintora(7).desenhar(tela, progresso, 3.0, 0.0)
    return pygame.mask.from_threshold(tela, TELA_CRUA, (1, 1, 1, 255)).count()


def test_quadro_comeca_em_branco():
    assert tela_crua(0) > tela_crua(0.5)


def test_quadro_termina_todo_pintado():
    assert tela_crua(1) == 0
