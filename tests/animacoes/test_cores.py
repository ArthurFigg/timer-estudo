from timer_estudo.animacoes.cores import misturar


def test_misturar_no_zero_devolve_a_primeira_cor():
    assert misturar((0, 0, 0), (200, 100, 50), 0) == (0, 0, 0)


def test_misturar_no_meio_fica_entre_as_cores():
    assert misturar((0, 0, 0), (200, 100, 50), 0.5) == (100, 50, 25)


def test_misturar_fora_do_intervalo_fica_no_limite():
    assert misturar((0, 0, 0), (200, 100, 50), 3) == (200, 100, 50)
