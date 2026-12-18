"""Coreografia da luta: onde cada lutador está e que golpe faz em cada instante.

Só números, sem desenho, para poder testar. O lutador "a" começa à esquerda.
Metade do ciclo "a" ataca; na outra metade é a vez de "b".
"""

import math
from dataclasses import dataclass, replace

Membro = tuple[float, float]  # ângulo (0 = para a frente) e tamanho
Membros = tuple[Membro, Membro, Membro, Membro]  # braço frente, braço trás, pernas

GUARDA: Membros = ((-1.1, 6), (-1.3, 5), (1.2, 11), (2.0, 11))
SOCO: Membros = ((0.0, 10), (-1.3, 5), (1.0, 11), (2.2, 11))
SOCO_TRAS: Membros = ((-1.1, 6), (-0.1, 10), (1.0, 11), (2.2, 11))
CHUTE: Membros = ((-1.6, 6), (-2.4, 6), (-0.2, 11), (1.8, 11))
DEFESA: Membros = ((-1.5, 5), (-1.7, 5), (1.3, 11), (1.9, 11))
VOANDO: Membros = ((2.6, 8), (2.9, 8), (0.5, 10), (0.9, 10))
PULO: Membros = ((-0.9, 6), (-1.2, 6), (0.6, 7), (1.6, 7))
VOADORA: Membros = ((-2.5, 7), (-2.8, 7), (0.15, 12), (2.4, 8))
RAJADA: Membros = ((-0.05, 9), (0.05, 9), (1.1, 11), (2.1, 11))

AFASTADO, PERTO, LONGE = 28.0, 7.0, 34.0
ALTURA_PULO = 22.0
INICIO_RAJADA = 0.97  # perto do fim da sessão, os dois disparam rajadas


@dataclass(frozen=True)
class Lutador:
    x: float  # distância do centro da arena (negativo = esquerda)
    altura: float  # acima do chão
    membros: Membros
    olha_direita: bool
    rapido: bool = False  # desenha rastro de velocidade


@dataclass(frozen=True)
class Momento:
    a: Lutador
    b: Lutador
    impacto: tuple[float, float, float] | None = None  # x, altura, força 0-1
    tremor: float = 0.0
    poeira: float | None = None  # x onde alguém caiu
    rajada: bool = False


def _entre(a: float, b: float, t: float) -> float:
    return a + (b - a) * max(0.0, min(1.0, t))


def _suave(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _arco(t: float, altura: float) -> float:
    return math.sin(max(0.0, min(1.0, t)) * math.pi) * altura


def _quique(t: float) -> float:
    return abs(math.sin(t * 9)) * 1.5


def _par(xa, ya, ma, xb, yb, mb, **extra) -> Momento:
    a = Lutador(xa, ya, ma, True, extra.pop("rapido_a", False))
    b = Lutador(xb, yb, mb, False, extra.pop("rapido_b", False))
    return Momento(a, b, **extra)


# cada trecho recebe t de 0 a 1 e o tempo absoluto (para quiques e tremidas)


def _encarar(t, tempo):
    q = _quique(tempo)
    return _par(-AFASTADO, q, GUARDA, AFASTADO, _quique(tempo + 0.4), GUARDA)


def _avancar(t, tempo):
    d = _entre(AFASTADO, PERTO, _suave(t))
    return _par(-d, 0, GUARDA, d, 0, GUARDA, rapido_a=True, rapido_b=True)


def _trocar(t, tempo):
    golpe = int(t * 6)
    local = t * 6 - golpe
    arrasta = math.sin(t * 12) * 1.5
    impacto = (0.0, 18.0, 0.5) if local < 0.25 else None
    if golpe % 2 == 0:
        ma, mb = (SOCO if golpe % 4 == 0 else SOCO_TRAS), DEFESA
    else:
        ma, mb = DEFESA, (SOCO if golpe % 4 == 1 else SOCO_TRAS)
    return _par(-PERTO + arrasta, 0, ma, PERTO + arrasta, 0, mb, impacto=impacto)


def _chutar(t, tempo):
    if t < 0.35:
        return _par(-PERTO, 0, CHUTE if t > 0.15 else GUARDA, PERTO, 0, DEFESA)
    voo = (t - 0.35) / 0.65
    xb = _entre(PERTO, LONGE, _suave(voo))
    impacto = (PERTO - 2, 14.0, 1.0) if voo < 0.2 else None
    tremor = 1.0 - voo if voo < 0.5 else 0.0
    return _par(
        -PERTO, 0, CHUTE, xb, _arco(voo, 6), VOANDO, impacto=impacto, tremor=tremor
    )


def _recuperar(t, tempo):
    poeira = LONGE if t < 0.3 else None
    return _par(
        -PERTO - 3 * t,
        0,
        GUARDA,
        LONGE,
        0,
        GUARDA if t > 0.3 else VOANDO,
        poeira=poeira,
    )


def _saltar(t, tempo):
    s = _suave(t)
    xa, xb = _entre(-PERTO - 3, -5, s), _entre(LONGE, 5, s)
    altura = ALTURA_PULO * s
    return _par(xa, altura, PULO, xb, altura, PULO, rapido_a=True, rapido_b=True)


def _no_ar(t, tempo):
    golpe = int(t * 7)
    local = t * 7 - golpe
    flutua = math.sin(t * 9) * 2
    impacto = (0.0, ALTURA_PULO + 14, 0.7) if local < 0.3 else None
    ma, mb = (CHUTE, DEFESA) if golpe % 2 == 0 else (DEFESA, SOCO)
    return _par(
        -5,
        ALTURA_PULO + flutua,
        ma,
        5,
        ALTURA_PULO - flutua,
        mb,
        impacto=impacto,
        rapido_a=True,
        rapido_b=True,
    )


def _derrubar(t, tempo):
    s = _suave(t)
    xa, ya = _entre(-5, -LONGE, s), _entre(ALTURA_PULO, 0, t)
    xb, yb = _entre(5, 12, s), _entre(ALTURA_PULO, 0, s)
    impacto = (-3.0, ALTURA_PULO + 12, 1.0) if t < 0.2 else None
    poeira = -LONGE if t > 0.85 else None
    return _par(
        xa,
        ya,
        VOANDO,
        xb,
        yb,
        VOADORA if t < 0.6 else GUARDA,
        impacto=impacto,
        tremor=0.8 * (1 - t),
        poeira=poeira,
    )


def _desviar(t, tempo):
    """'a' avança; 'b' salta por cima dele e cai do outro lado."""
    xa = _entre(-LONGE, 0, _suave(min(1.0, t * 1.6)))
    xb = _entre(12, -AFASTADO, _suave(t))
    b_olha_direita = t > 0.5
    a = Lutador(xa, 0, SOCO if t > 0.4 else GUARDA, t < 0.6, rapido=True)
    b = Lutador(xb, _arco(t, 30), PULO, b_olha_direita, rapido=True)
    return Momento(a, b)


def _voltar(t, tempo):
    """Os dois trocam de lado e voltam para a posição inicial, já espelhada."""
    s = _suave(t)
    a = Lutador(_entre(0, AFASTADO, s), _arco(t, 8), PULO, False)
    b = Lutador(_entre(-AFASTADO, -AFASTADO, s), _quique(tempo), GUARDA, True)
    return Momento(a, b)


METADE = (
    (1.0, _encarar),
    (0.5, _avancar),
    (1.8, _trocar),
    (0.7, _chutar),
    (0.5, _recuperar),
    (0.6, _saltar),
    (1.4, _no_ar),
    (0.7, _derrubar),
    (0.9, _desviar),
    (0.6, _voltar),
)
DURACAO_METADE = sum(d for d, _ in METADE)
CICLO = 2 * DURACAO_METADE


def _trocar_papeis(m: Momento) -> Momento:
    """Na segunda metade, "b" ataca: ele já terminou a primeira metade no lado de
    quem ataca, então basta trocar quem é quem, sem mexer nas posições."""
    return replace(m, a=m.b, b=m.a)


def _rajadas(tempo: float) -> Momento:
    tremor = 0.4 + 0.2 * math.sin(tempo * 20)
    return _par(-AFASTADO, 0, RAJADA, AFASTADO, 0, RAJADA, tremor=tremor, rajada=True)


def momento(tempo: float, progresso: float) -> Momento:
    """Estado da luta no instante `tempo`; perto do fim da sessão, vira rajada."""
    if progresso >= INICIO_RAJADA:
        return _rajadas(tempo)
    fase = tempo % CICLO
    segunda_metade = fase >= DURACAO_METADE
    fase -= DURACAO_METADE if segunda_metade else 0
    for duracao, trecho in METADE:
        if fase < duracao:
            resultado = trecho(fase / duracao, tempo)
            return _trocar_papeis(resultado) if segunda_metade else resultado
        fase -= duracao
    return _encarar(0, tempo)
