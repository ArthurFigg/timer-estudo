import pygame

from timer_estudo.animacoes.treino import CenaTreino


def foto(progresso=0.5, tempo=2.0, noite=0.0):
    tela = pygame.Surface((160, 120))
    CenaTreino(7).desenhar(tela, progresso, tempo, noite)
    return pygame.image.tobytes(tela, "RGB")


def test_aura_aparece_quando_a_sessao_avanca():
    assert foto(progresso=0.0) != foto(progresso=0.4)


def test_jantar_na_pausa_se_mexe():
    assert foto(noite=1, tempo=2) != foto(noite=1, tempo=6)


def test_os_dois_lutadores_tem_roupas_diferentes():
    cena = CenaTreino(7)
    assert cena.visuais[0].kimono != cena.visuais[1].kimono
