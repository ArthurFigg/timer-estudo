from timer_estudo import repositorio
from timer_estudo.sessao import Sessao


def test_carregar_sem_arquivo_retorna_none(tmp_path):
    assert repositorio.carregar(tmp_path / "nada.json") is None


def test_carregar_arquivo_estragado_retorna_none(tmp_path):
    caminho = tmp_path / "s.json"
    caminho.write_text("{quebrado", encoding="utf-8")
    assert repositorio.carregar(caminho) is None


def test_salvar_e_carregar_mantem_meta(tmp_path):
    caminho = tmp_path / "s.json"
    repositorio.salvar(Sessao(meta=600, limite_pausa=60), caminho)
    assert repositorio.carregar(caminho).meta == 600


def test_apagar_remove_arquivo(tmp_path):
    caminho = tmp_path / "s.json"
    repositorio.salvar(Sessao(meta=600, limite_pausa=60), caminho)
    repositorio.apagar(caminho)
    assert not caminho.exists()
