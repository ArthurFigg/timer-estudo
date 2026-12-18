import time
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum

from timer_estudo.excecoes import SemSaldoDePausa


class Modo(str, Enum):
    ESTUDO = "estudo"
    PAUSA = "pausa"
    FIM = "fim"


class Evento(Enum):
    NADA = "nada"
    SALDO_ACABOU = "saldo_acabou"
    CONCLUIDA = "concluida"


@dataclass
class Sessao:
    """Sessão de estudo com meta e saldo de pausa, em segundos.

    O tempo é calculado a partir de marcas do relógio (não de contagem de tiques),
    então a sessão sobrevive a fechar e reabrir o app.
    """

    meta: float
    limite_pausa: float
    relogio: Callable[[], float] = field(default=time.time, repr=False)
    estudado_base: float = 0.0
    pausa_base: float = 0.0
    modo: Modo = Modo.ESTUDO
    desde: float = field(default=-1.0)
    pausas: list[float] = field(default_factory=list)
    animacao: str = "arvore"
    semente: int = 0  # desenho da animação; igual ao reabrir o app

    def __post_init__(self) -> None:
        if self.desde < 0:
            self.desde = self.relogio()

    def _corrido(self) -> float:
        return self.relogio() - self.desde

    @property
    def estudado(self) -> float:
        extra = self._corrido() if self.modo is Modo.ESTUDO else 0.0
        return min(self.meta, self.estudado_base + extra)

    @property
    def pausa_usada(self) -> float:
        extra = self._corrido() if self.modo is Modo.PAUSA else 0.0
        return min(self.limite_pausa, self.pausa_base + extra)

    @property
    def saldo_pausa(self) -> float:
        return self.limite_pausa - self.pausa_usada

    @property
    def restante(self) -> float:
        return self.meta - self.estudado

    @property
    def progresso(self) -> float:
        """Fração da meta já estudada, de 0 a 1; guia a animação."""
        return self.estudado / self.meta if self.meta > 0 else 1.0

    @property
    def pausa_atual(self) -> float:
        if self.modo is not Modo.PAUSA:
            return 0.0
        return self.pausas[-1] + (self.pausa_usada - self.pausa_base)

    def pausar(self) -> None:
        if self.modo is not Modo.ESTUDO:
            return
        if self.saldo_pausa <= 0:
            raise SemSaldoDePausa("Saldo de pausa zerado.")
        self._fechar_trecho()
        self.modo = Modo.PAUSA
        self.pausas.append(0.0)

    def voltar(self) -> None:
        if self.modo is not Modo.PAUSA:
            return
        self._fechar_trecho()
        self.modo = Modo.ESTUDO

    def _fechar_trecho(self) -> None:
        corrido = self._corrido()
        if self.modo is Modo.ESTUDO:
            self.estudado_base += corrido
        elif self.modo is Modo.PAUSA:
            self.pausa_base += corrido
            self.pausas[-1] += corrido
        self.desde = self.relogio()

    def atualizar(self) -> Evento:
        """Aplica os limites: saldo de pausa acabou ou meta de estudo cumprida."""
        evento = Evento.NADA
        if self.modo is Modo.PAUSA and self.pausa_base + self._corrido() >= (
            self.limite_pausa
        ):
            self._encerrar_pausa_no_limite()
            evento = Evento.SALDO_ACABOU
        if self.modo is Modo.ESTUDO and self.estudado_base + self._corrido() >= (
            self.meta
        ):
            self.estudado_base = self.meta
            self.modo = Modo.FIM
            evento = Evento.CONCLUIDA
        return evento

    def _encerrar_pausa_no_limite(self) -> None:
        # o que passou do limite vira estudo (ex.: app fechado durante a pausa)
        excesso = self.pausa_base + self._corrido() - self.limite_pausa
        self.pausas[-1] += self.limite_pausa - self.pausa_base
        self.pausa_base = self.limite_pausa
        self.modo = Modo.ESTUDO
        self.desde = self.relogio() - excesso

    def para_dict(self) -> dict:
        return {
            "meta": self.meta,
            "limite_pausa": self.limite_pausa,
            "estudado_base": self.estudado_base,
            "pausa_base": self.pausa_base,
            "modo": self.modo.value,
            "desde": self.desde,
            "pausas": self.pausas,
            "animacao": self.animacao,
            "semente": self.semente,
        }

    @classmethod
    def de_dict(cls, dados: dict, relogio: Callable[[], float] = time.time) -> "Sessao":
        return cls(**{**dados, "modo": Modo(dados["modo"])}, relogio=relogio)
