# Timer de estudo

Timer de estudo com **saldo de pausa** e uma **animação em pixel art** que cresce com o tempo estudado e termina junto com a sessão. Janela estilo miniplayer: estica, encolhe e pode ficar por cima das outras.

Parecido com o Pomodoro, mas livre: você define quanto vai estudar hoje e quanto de pausa pode ter na sessão. Pausa quando quiser, quantas vezes quiser — o tempo sai do saldo. Quando o saldo zera, o estudo volta sozinho.

## Como funciona

- Só conta como estudo o tempo em que você não está em pausa.
- A pausa nunca passa do limite: ao zerar o saldo, o app apita, vem para a frente e volta ao estudo.
- A sessão fica salva em `~/.timer-estudo/sessao.json`: fechar e reabrir o app continua de onde parou.
- O nome da janela mostra o tempo (ex.: `24:10 · Estudo`), visível na barra de tarefas.
- Ao começar, você escolhe a animação: árvore crescendo (campo com plantas), pessoa pintando (à beira de um lago) ou torneio de artes marciais (dois lutadores trocando golpes pela arena; no fim, rajadas de energia).
- Na pausa a cena anoitece (a pintora cochila, os lutadores sentam e comem juntos); ao voltar, amanhece.
- Encerrou antes do fim, a animação é descartada.
- Com o mouse fora da janela, só a animação e o tempo; os botões aparecem com o mouse por cima. Espaço pausa e volta.

## Rodar

Precisa do [uv](https://docs.astral.sh/uv/) e Python 3.11+. A janela usa [pygame-ce](https://pyga.me/).

```bash
uv sync
uvw run timer-estudo      # abre sem terminal (Windows)
uv run timer-estudo       # abre com terminal
```

Ou clique duas vezes em `abrir-timer.pyw`. A versão anterior, em tkinter, abre com `uvw run timer-estudo-antigo`.

## Testes

```bash
uv run pytest -v
```

A regra do tempo (`timer_estudo/sessao.py`) é separada da janela e testada com um relógio falso, sem esperar tempo real. As animações são desenhadas por código, então os testes conferem as cenas sem abrir janela.

## Estrutura

```
timer_estudo/
    sessao.py       # regra: estudo, pausa, saldo, fim
    repositorio.py  # salvar e carregar a sessão em JSON
    animacoes/      # cenas em pixel art desenhadas por código (árvore, pintora, torneio), cada uma com seu fundo
    interface/      # janela pygame: telas de configuração, sessão e fim
    janela.py       # versão anterior, em tkinter
    excecoes.py
tests/
web/index.html      # primeira versão, como página web
```

## Nova animação

Uma cena é uma classe com `nome` e `desenhar(tela, progresso, tempo, noite)`, registrada em `timer_estudo/animacoes/catalogo.py`. A cena desenha numa tela pequena (120 px de altura) e o app amplia sem borrar.
