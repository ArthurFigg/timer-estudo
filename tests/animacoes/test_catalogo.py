import pytest

from timer_estudo.animacoes import criar, nomes
from timer_estudo.excecoes import AnimacaoDesconhecida


def test_catalogo_tem_a_arvore():
    assert "arvore" in nomes()


def test_criar_animacao_desconhecida_da_erro():
    with pytest.raises(AnimacaoDesconhecida):
        criar("nao-existe", semente=1)


def test_catalogo_tem_as_tres_animacoes():
    assert set(nomes()) == {"arvore", "pintora", "treino"}
