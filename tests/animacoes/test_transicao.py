import pytest

from timer_estudo.animacoes.transicao import Transicao


def test_transicao_anda_em_direcao_ao_alvo():
    transicao = Transicao(duracao=2)
    assert transicao.avancar(1, dt=1) == 0.5


def test_transicao_nao_passa_do_alvo():
    transicao = Transicao(duracao=2)
    assert transicao.avancar(1, dt=10) == 1


def test_transicao_volta_quando_o_alvo_cai():
    transicao = Transicao(duracao=2, valor=1)
    assert transicao.avancar(0, dt=0.5) == pytest.approx(0.75)


def test_transicao_sem_duracao_pula_direto():
    transicao = Transicao(duracao=0)
    assert transicao.avancar(1, dt=0.01) == 1
