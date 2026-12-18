# Clique duas vezes para abrir o timer sem janela de terminal.
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from timer_estudo.interface import iniciar  # noqa: E402

iniciar()
