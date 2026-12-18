class Transicao:
    """Valor de 0 a 1 que anda até o alvo em `duracao` segundos, sem pulo.

    Usado para a cena virar noite aos poucos ao pausar e amanhecer ao voltar.
    """

    def __init__(self, duracao: float, valor: float = 0.0) -> None:
        self.duracao = duracao
        self.valor = valor

    def avancar(self, alvo: float, dt: float) -> float:
        passo = dt / self.duracao if self.duracao > 0 else 1.0
        if self.valor < alvo:
            self.valor = min(alvo, self.valor + passo)
        else:
            self.valor = max(alvo, self.valor - passo)
        return self.valor
