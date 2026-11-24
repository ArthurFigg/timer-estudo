import json
import logging
from pathlib import Path

from timer_estudo.sessao import Sessao

log = logging.getLogger(__name__)

CAMINHO_PADRAO = Path.home() / ".timer-estudo" / "sessao.json"


def salvar(sessao: Sessao, caminho: Path = CAMINHO_PADRAO) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(sessao.para_dict()), encoding="utf-8")


def carregar(caminho: Path = CAMINHO_PADRAO) -> Sessao | None:
    if not caminho.exists():
        return None
    try:
        return Sessao.de_dict(json.loads(caminho.read_text(encoding="utf-8")))
    except (ValueError, KeyError, TypeError):
        log.warning("Sessão salva ilegível, começando do zero: %s", caminho)
        return None


def apagar(caminho: Path = CAMINHO_PADRAO) -> None:
    caminho.unlink(missing_ok=True)
