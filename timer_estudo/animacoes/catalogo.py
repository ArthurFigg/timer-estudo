from typing import Protocol

import pygame

from timer_estudo.animacoes.arvore import CenaArvore
from timer_estudo.animacoes.pintora import CenaPintora
from timer_estudo.animacoes.treino import CenaTreino
from timer_estudo.excecoes import AnimacaoDesconhecida


class Cena(Protocol):
    nome: str

    def desenhar(
        self, tela: pygame.Surface, progresso: float, tempo: float, noite: float
    ) -> None: ...


CATALOGO: dict[str, type] = {
    "arvore": CenaArvore,
    "pintora": CenaPintora,
    "treino": CenaTreino,
}


def criar(chave: str, semente: int) -> Cena:
    if chave not in CATALOGO:
        raise AnimacaoDesconhecida(f"Animação '{chave}' não existe.")
    return CATALOGO[chave](semente)


def nomes() -> dict[str, str]:
    """Chave → nome para mostrar na tela de escolha."""
    return {chave: classe.nome for chave, classe in CATALOGO.items()}
