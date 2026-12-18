import pygame

from tests.interface.conftest import clique, tecla
from timer_estudo.interface.controles import Botao, CampoNumero, Chave


def campo(valor=10):
    return CampoNumero(valor, 1, 120, passo=5, area=pygame.Rect(0, 0, 90, 20))


def test_botao_chama_a_acao_ao_clicar_dentro():
    chamadas = []
    botao = Botao(
        "ok", lambda: chamadas.append(1), (0, 0, 0), area=pygame.Rect(0, 0, 50, 20)
    )
    botao.tratar(clique((10, 10)))
    assert chamadas == [1]


def test_botao_ignora_clique_fora():
    chamadas = []
    botao = Botao(
        "ok", lambda: chamadas.append(1), (0, 0, 0), area=pygame.Rect(0, 0, 50, 20)
    )
    botao.tratar(clique((80, 10)))
    assert chamadas == []


def test_botao_inativo_nao_chama_a_acao():
    chamadas = []
    botao = Botao(
        "ok", lambda: chamadas.append(1), (0, 0, 0), False, pygame.Rect(0, 0, 50, 20)
    )
    botao.tratar(clique((10, 10)))
    assert chamadas == []


def test_campo_mais_soma_o_passo():
    c = campo()
    c.tratar(clique((85, 10)))
    assert c.valor == 15


def test_campo_menos_subtrai_o_passo():
    c = campo()
    c.tratar(clique((5, 10)))
    assert c.valor == 5


def test_campo_nao_passa_do_minimo():
    c = campo(3)
    c.tratar(clique((5, 10)))
    assert c.valor == 1


def test_campo_aceita_digitar_depois_de_clicar_no_meio():
    c = campo(0)
    c.tratar(clique((45, 10)))
    c.tratar(tecla(pygame.K_2, "2"))
    c.tratar(tecla(pygame.K_5, "5"))
    assert c.valor == 25


def test_campo_digitado_respeita_o_maximo():
    c = campo(99)
    c.tratar(clique((45, 10)))
    c.tratar(tecla(pygame.K_9, "9"))
    assert c.valor == 120


def test_campo_apagar_tira_o_ultimo_digito():
    c = campo(25)
    c.tratar(clique((45, 10)))
    c.tratar(tecla(pygame.K_BACKSPACE))
    assert c.valor == 2


def test_campo_enter_corrige_valor_abaixo_do_minimo():
    c = campo(25)
    c.tratar(clique((45, 10)))
    c.tratar(tecla(pygame.K_BACKSPACE))
    c.tratar(tecla(pygame.K_BACKSPACE))
    c.tratar(tecla(pygame.K_RETURN))
    assert c.valor == 1


def test_chave_inverte_e_avisa():
    avisos = []
    chave = Chave("topo", True, avisos.append, area=pygame.Rect(0, 0, 40, 20))
    chave.tratar(clique((5, 5)))
    assert avisos == [False]
