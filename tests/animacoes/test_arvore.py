import pygame
import pytest

from timer_estudo.animacoes.arvore import CASCA, CenaArvore


def desenhar(progresso=0.5, noite=0.0, semente=7, tempo=3.0):
    tela = pygame.Surface((160, 120))
    CenaArvore(semente).desenhar(tela, progresso, tempo, noite)
    return tela


def pixels_de(tela, cor):
    return pygame.mask.from_threshold(tela, cor, (1, 1, 1, 255)).count()


def brilho(tela):
    r, g, b, _ = pygame.transform.average_color(tela)
    return r + g + b


@pytest.mark.parametrize("progresso", [0, 0.01, 0.5, 1])
def test_arvore_desenha_em_qualquer_momento_da_sessao(progresso):
    assert desenhar(progresso).size == (160, 120)


def test_arvore_cresce_com_o_progresso():
    assert pixels_de(desenhar(0.7), CASCA) > pixels_de(desenhar(0.1), CASCA)


def test_mesma_semente_gera_a_mesma_arvore():
    a, b = desenhar(semente=3), desenhar(semente=3)
    assert pygame.image.tobytes(a, "RGB") == pygame.image.tobytes(b, "RGB")


def test_sementes_diferentes_geram_arvores_diferentes():
    a, b = desenhar(semente=3), desenhar(semente=4)
    assert pygame.image.tobytes(a, "RGB") != pygame.image.tobytes(b, "RGB")


def test_noite_escurece_a_cena():
    assert brilho(desenhar(noite=1)) < brilho(desenhar(noite=0))


def test_fundo_se_mexe_com_o_tempo():
    a, b = desenhar(tempo=1), desenhar(tempo=5)
    assert pygame.image.tobytes(a, "RGB") != pygame.image.tobytes(b, "RGB")


def test_cena_funciona_em_janela_larga():
    tela = pygame.Surface((360, 120))
    CenaArvore(1).desenhar(tela, 1, 0, 0)
    assert pixels_de(tela, CASCA) > 0
