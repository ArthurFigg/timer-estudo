from timer_estudo.animacoes.escala import (
    ALTURA_CENA,
    LARGURA_MAX,
    LARGURA_MIN,
    resolucao_cena,
)


def test_altura_da_cena_e_sempre_fixa():
    assert resolucao_cena(900, 300)[1] == ALTURA_CENA


def test_largura_segue_a_proporcao_da_janela():
    assert resolucao_cena(400, 300)[0] == 160


def test_janela_muito_larga_respeita_o_maximo():
    assert resolucao_cena(5000, 100)[0] == LARGURA_MAX


def test_janela_muito_estreita_respeita_o_minimo():
    assert resolucao_cena(50, 800)[0] == LARGURA_MIN


def test_janela_com_altura_zero_nao_quebra():
    assert resolucao_cena(300, 0)[0] == LARGURA_MAX
