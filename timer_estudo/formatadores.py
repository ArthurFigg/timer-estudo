def formatar(segundos: float) -> str:
    s = max(0, round(segundos))
    h, m, x = s // 3600, s % 3600 // 60, s % 60
    return f"{h}:{m:02d}:{x:02d}" if h else f"{m:02d}:{x:02d}"


def contar_pausas(quantidade: int) -> str:
    return f"{quantidade} pausa" if quantidade == 1 else f"{quantidade} pausas"
