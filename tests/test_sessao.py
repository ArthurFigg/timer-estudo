import pytest

from timer_estudo.excecoes import SemSaldoDePausa
from timer_estudo.sessao import Evento, Modo, Sessao


class RelogioFalso:
    def __init__(self) -> None:
        self.t = 1000.0

    def __call__(self) -> float:
        return self.t

    def andar(self, segundos: float) -> None:
        self.t += segundos


@pytest.fixture
def relogio():
    return RelogioFalso()


@pytest.fixture
def sessao(relogio):
    return Sessao(meta=600, limite_pausa=120, relogio=relogio)


def test_estudo_conta_tempo_enquanto_estuda(sessao, relogio):
    relogio.andar(100)
    assert sessao.estudado == 100


def test_pausa_nao_conta_como_estudo(sessao, relogio):
    relogio.andar(100)
    sessao.pausar()
    relogio.andar(50)
    assert sessao.estudado == 100


def test_pausa_gasta_saldo(sessao, relogio):
    sessao.pausar()
    relogio.andar(50)
    assert sessao.saldo_pausa == 70


def test_varias_pausas_somam_no_mesmo_saldo(sessao, relogio):
    sessao.pausar()
    relogio.andar(30)
    sessao.voltar()
    relogio.andar(10)
    sessao.pausar()
    relogio.andar(40)
    assert sessao.pausa_usada == 70


def test_saldo_acabou_volta_ao_estudo(sessao, relogio):
    sessao.pausar()
    relogio.andar(120)
    sessao.atualizar()
    assert sessao.modo is Modo.ESTUDO


def test_saldo_acabou_avisa_evento(sessao, relogio):
    sessao.pausar()
    relogio.andar(120)
    assert sessao.atualizar() is Evento.SALDO_ACABOU


def test_pausa_nunca_passa_do_limite(sessao, relogio):
    sessao.pausar()
    relogio.andar(500)
    sessao.atualizar()
    assert sessao.pausa_usada == 120


def test_tempo_alem_do_limite_vira_estudo(sessao, relogio):
    sessao.pausar()
    relogio.andar(150)
    sessao.atualizar()
    assert sessao.estudado == 30


def test_pausar_sem_saldo_da_erro(sessao, relogio):
    sessao.pausar()
    relogio.andar(120)
    sessao.atualizar()
    with pytest.raises(SemSaldoDePausa):
        sessao.pausar()


def test_pausa_zero_nao_deixa_pausar(relogio):
    sessao = Sessao(meta=600, limite_pausa=0, relogio=relogio)
    with pytest.raises(SemSaldoDePausa):
        sessao.pausar()


def test_meta_cumprida_encerra_sessao(sessao, relogio):
    relogio.andar(600)
    assert sessao.atualizar() is Evento.CONCLUIDA


def test_meta_cumprida_vai_para_fim(sessao, relogio):
    relogio.andar(700)
    sessao.atualizar()
    assert sessao.modo is Modo.FIM


def test_duracao_de_cada_pausa_fica_registrada(sessao, relogio):
    sessao.pausar()
    relogio.andar(30)
    sessao.voltar()
    sessao.pausar()
    relogio.andar(20)
    sessao.voltar()
    assert sessao.pausas == [30, 20]


def test_pausa_cortada_no_limite_registra_so_o_limite(sessao, relogio):
    sessao.pausar()
    relogio.andar(300)
    sessao.atualizar()
    assert sessao.pausas == [120]


def test_salvar_e_carregar_mantem_estado(sessao, relogio):
    relogio.andar(100)
    sessao.pausar()
    copia = Sessao.de_dict(sessao.para_dict(), relogio=relogio)
    relogio.andar(10)
    assert copia.saldo_pausa == 110


def test_progresso_comeca_em_zero(sessao):
    assert sessao.progresso == 0


def test_progresso_acompanha_o_estudo(sessao, relogio):
    relogio.andar(150)
    assert sessao.progresso == 0.25


def test_progresso_para_durante_a_pausa(sessao, relogio):
    relogio.andar(150)
    sessao.pausar()
    relogio.andar(60)
    assert sessao.progresso == 0.25


def test_progresso_chega_a_um_no_fim(sessao, relogio):
    relogio.andar(700)
    sessao.atualizar()
    assert sessao.progresso == 1


def test_animacao_escolhida_sobrevive_a_salvar(relogio):
    original = Sessao(meta=600, limite_pausa=120, relogio=relogio, animacao="x")
    copia = Sessao.de_dict(original.para_dict(), relogio=relogio)
    assert copia.animacao == "x"


def test_sessao_salva_sem_animacao_usa_a_arvore(sessao, relogio):
    dados = sessao.para_dict()
    del dados["animacao"]
    assert Sessao.de_dict(dados, relogio=relogio).animacao == "arvore"


def test_semente_sobrevive_a_salvar(relogio):
    original = Sessao(meta=600, limite_pausa=120, relogio=relogio, semente=42)
    copia = Sessao.de_dict(original.para_dict(), relogio=relogio)
    assert copia.semente == 42
