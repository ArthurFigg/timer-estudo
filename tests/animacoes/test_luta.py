import pytest

from timer_estudo.animacoes.luta import (
    CICLO,
    DURACAO_METADE,
    INICIO_RAJADA,
    LONGE,
    momento,
)

QUADRO = 1 / 30


def ciclo_inteiro():
    t = 0.0
    while t < CICLO:
        yield momento(t, 0.5)
        t += QUADRO


def test_lutador_a_comeca_na_esquerda():
    assert momento(0.1, 0.5).a.x < 0


def test_lutador_a_comeca_olhando_para_o_rival():
    assert momento(0.1, 0.5).a.olha_direita is True


def test_na_segunda_metade_b_comeca_atacando_da_esquerda():
    assert momento(DURACAO_METADE + 0.1, 0.5).b.x < 0


def test_luta_se_repete_a_cada_ciclo():
    assert momento(2.2, 0.5).a.x == pytest.approx(momento(2.2 + CICLO, 0.5).a.x)


def test_luta_tem_golpes_que_acertam():
    assert any(m.impacto for m in ciclo_inteiro())


def test_lutadores_nunca_saem_da_arena():
    assert all(abs(m.a.x) <= LONGE and abs(m.b.x) <= LONGE for m in ciclo_inteiro())


def test_lutadores_pulam_durante_a_luta():
    assert max(m.a.altura for m in ciclo_inteiro()) > 15


def test_movimento_nao_da_saltos_entre_quadros():
    anterior = momento(0, 0.5)
    pior = 0.0
    for m in ciclo_inteiro():
        pior = max(pior, abs(m.a.x - anterior.a.x), abs(m.b.x - anterior.b.x))
        anterior = m
    assert pior < 4


def test_sem_rajada_antes_do_fim():
    assert not momento(5, INICIO_RAJADA - 0.01).rajada


@pytest.mark.parametrize("progresso", [INICIO_RAJADA, 1.0])
def test_rajada_no_fim_da_sessao(progresso):
    assert momento(5, progresso).rajada
