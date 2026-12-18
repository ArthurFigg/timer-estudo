import pygame
import pytest

from timer_estudo.animacoes import CATALOGO, criar


def desenhar(chave, progresso=0.5, noite=0.0, tempo=3.0, semente=7, largura=160):
    tela = pygame.Surface((largura, 120))
    criar(chave, semente).desenhar(tela, progresso, tempo, noite)
    return tela


def imagem(tela):
    return pygame.image.tobytes(tela, "RGB")


def brilho(tela):
    r, g, b, _ = pygame.transform.average_color(tela)
    return r + g + b


TODAS = sorted(CATALOGO)


@pytest.mark.parametrize("chave", TODAS)
@pytest.mark.parametrize("progresso", [0, 0.5, 1])
@pytest.mark.parametrize("noite", [0, 1])
def test_cena_desenha_em_qualquer_momento(chave, progresso, noite):
    assert desenhar(chave, progresso, noite).size == (160, 120)


@pytest.mark.parametrize("chave", TODAS)
def test_cena_tem_nome_para_a_tela_de_escolha(chave):
    assert CATALOGO[chave].nome


@pytest.mark.parametrize("chave", TODAS)
def test_cena_muda_com_o_progresso(chave):
    assert imagem(desenhar(chave, 0.1)) != imagem(desenhar(chave, 0.9))


@pytest.mark.parametrize("chave", TODAS)
def test_cena_se_mexe_com_o_tempo(chave):
    assert imagem(desenhar(chave, tempo=1)) != imagem(desenhar(chave, tempo=5))


@pytest.mark.parametrize("chave", TODAS)
def test_pausa_escurece_a_cena(chave):
    assert brilho(desenhar(chave, noite=1)) < brilho(desenhar(chave, noite=0))


@pytest.mark.parametrize("chave", TODAS)
def test_mesma_semente_desenha_igual(chave):
    assert imagem(desenhar(chave)) == imagem(desenhar(chave))


@pytest.mark.parametrize("chave", TODAS)
@pytest.mark.parametrize("largura", [80, 360])
def test_cena_cabe_em_janela_estreita_ou_larga(chave, largura):
    assert desenhar(chave, largura=largura).width == largura
