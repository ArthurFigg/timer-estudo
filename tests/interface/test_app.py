import pygame

from tests.interface.conftest import tecla
from timer_estudo import repositorio
from timer_estudo.sessao import Modo, Sessao


def andar(app, quadros=5):
    for _ in range(quadros):
        app.passo([], 1 / 30)
        app.desenhar()


def test_app_sem_sessao_abre_na_configuracao(app):
    assert app.tela is app.config


def test_comecar_cria_sessao_com_a_animacao_escolhida(app):
    app.comecar(25, 5, "arvore")
    assert app.sessao.animacao == "arvore"


def test_comecar_converte_minutos_em_segundos(app):
    app.comecar(25, 5, "arvore")
    assert app.sessao.meta == 1500


def test_comecar_salva_a_sessao(app):
    app.comecar(25, 5, "arvore")
    assert app.caminho.exists()


def test_enter_na_configuracao_comeca(app):
    app.passo([tecla(pygame.K_RETURN)], 1 / 30)
    assert app.tela is app.tela_sessao


def test_espaco_pausa_a_sessao(app):
    app.comecar(25, 5, "arvore")
    app.passo([tecla(pygame.K_SPACE)], 1 / 30)
    assert app.sessao.modo is Modo.PAUSA


def test_pausa_leva_a_cena_para_a_noite(app):
    app.comecar(25, 5, "arvore")
    app.alternar()
    andar(app, 90)
    assert app.noite.valor == 1


def test_nova_apaga_a_sessao_salva(app):
    app.comecar(25, 5, "arvore")
    app.nova()
    assert not app.caminho.exists()


def test_encerrar_pede_dois_cliques(app):
    app.comecar(25, 5, "arvore")
    app.tela_sessao._encerrar()
    assert app.sessao is not None


def test_encerrar_com_segundo_clique_volta_a_configuracao(app):
    app.comecar(25, 5, "arvore")
    app.tela_sessao._encerrar()
    app.tela_sessao._encerrar()
    assert app.tela is app.config


def test_mouse_fora_esconde_os_controles(app):
    app.comecar(25, 5, "arvore")
    app.passo([pygame.event.Event(pygame.WINDOWLEAVE)], 1 / 30)
    andar(app, 10)
    assert app.controles_visiveis.valor == 0


def test_fechar_para_o_app(app):
    app.passo([pygame.event.Event(pygame.QUIT)], 1 / 30)
    assert app.rodando is False


def test_sessao_concluida_salva_vai_para_configuracao(janela, tmp_path):
    caminho = tmp_path / "s.json"
    sessao = Sessao(meta=60, limite_pausa=0)
    sessao.modo = Modo.FIM
    repositorio.salvar(sessao, caminho)
    from timer_estudo.interface.app import App

    assert App(janela, caminho).tela.__class__.__name__ == "TelaConfig"


def test_animacao_que_sumiu_do_catalogo_usa_a_arvore(app):
    app.comecar(25, 5, "arvore")
    app.sessao.animacao = "nao-existe"
    andar(app, 2)
    assert ("nao-existe", app.sessao.semente) in app._cenas


def test_todas_as_telas_desenham_em_janela_minuscula(app, janela):
    janela.size = (150, 90)
    app.comecar(1, 1, "arvore")
    app.sessao.estudado_base = 60
    andar(app, 3)
    assert app.tela is app.fim
