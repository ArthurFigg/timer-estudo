# Timer de estudo

Timer de estudo com **saldo de pausa**, numa janela pequena que fica sempre por cima das outras.

Parecido com o Pomodoro, mas livre: você define quanto vai estudar hoje e quanto de pausa pode ter na sessão. Pausa quando quiser, quantas vezes quiser — o tempo sai do saldo. Quando o saldo zera, o estudo volta sozinho.

## Como funciona

- Só conta como estudo o tempo em que você não está em pausa.
- A pausa nunca passa do limite: ao zerar o saldo, o app apita, vem para a frente e volta ao estudo.
- A sessão fica salva em `~/.timer-estudo/sessao.json`: fechar e reabrir o app continua de onde parou.
- O nome da janela mostra o tempo (ex.: `24:10 · Estudo`), visível na barra de tarefas.

## Rodar

Precisa do [uv](https://docs.astral.sh/uv/) e Python 3.11+. Sem dependências externas (usa tkinter).

```bash
uv sync
uvw run timer-estudo      # abre sem terminal (Windows)
uv run timer-estudo       # abre com terminal
```

Ou clique duas vezes em `abrir-timer.pyw`.

## Testes

```bash
uv run pytest -v
```

A regra do tempo (`timer_estudo/sessao.py`) é separada da janela (`timer_estudo/janela.py`) e testada com um relógio falso, sem esperar tempo real.

## Estrutura

```
timer_estudo/
    sessao.py       # regra: estudo, pausa, saldo, fim
    repositorio.py  # salvar e carregar a sessão em JSON
    janela.py       # janela tkinter
    excecoes.py
tests/
web/index.html      # primeira versão, como página web
```

## Próxima versão (ideia)

Animação que acompanha a sessão e termina junto com ela — um broto que vira árvore, um artista que termina o desenho. Ver [IDEIAS.md](IDEIAS.md).
