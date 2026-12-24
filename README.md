<picture>
  <source media="(max-width: 600px)" srcset="docs/capa-m.svg">
  <img src="docs/capa.svg" width="100%" alt="Timer de estudo: saldo de pausa e uma cena que cresce enquanto você estuda">
</picture>

Você define quanto vai estudar e quanto de pausa pode ter. Enquanto estuda, uma **cena em pixel art** avança e termina junto com a sessão.

`Python` · `pygame-ce` · `JSON` · `pytest` · `uv`

<p align="center">
  <img src="docs/sessao.png" width="640" alt="Sessão em andamento: tempo restante, árvore crescendo e botões Pausar e Encerrar">
</p>

<sub>As telas usam dados de demonstração.</sub>

## O problema

O Pomodoro manda parar em horários fixos. Aqui a pausa é livre: você para quando quiser, quantas vezes quiser. O tempo sai de um saldo. Quando o saldo acaba, o estudo volta sozinho.

## Como funciona

```mermaid
flowchart TD
    A["Escolhe os minutos e a cena"] --> B["Estudando"]
    B -->|"pausar"| C["Em pausa, gastando o saldo"]
    C -->|"voltar ou saldo zerado"| B
    B -->|"meta cumprida"| D["Sessão concluída"]
```

- Só conta como estudo o tempo fora da pausa.
- Quando o saldo zera ou a sessão termina, o app apita e restaura a janela.
- A janela pode ficar pequena e por cima das outras.
- O título da janela mostra o tempo, visível na barra de tarefas.
- Sem o mouse por cima, ficam só a cena e o tempo. A barra de espaço pausa e volta.
- Se você encerrar antes do fim, a cena é descartada.

Na pausa a cena anoitece:

<p align="center">
  <img src="docs/pausa.png" width="640" alt="Pausa: a cena anoitece e o saldo de pausa aparece em vermelho">
</p>

São três cenas: a árvore crescendo, a pessoa pintando e o torneio de artes marciais.

<p align="center">
  <img src="docs/cena-pintora.png" width="420" alt="Cena da pessoa pintando à beira de um lago">
  <img src="docs/cena-treino.png" width="420" alt="Cena do torneio com dois lutadores na arena">
</p>

## Decisões técnicas

| Decisão | Por quê |
|---|---|
| O tempo é calculado pelo relógio, não por contagem | A sessão sobrevive a fechar e abrir o app |
| A regra do tempo não depende da janela | É testada com um relógio falso, sem esperar |
| As cenas são desenhadas por código | Não há arquivo de imagem, e ficam nítidas em qualquer tamanho |
| Sessão salva em `~/.timer-estudo/sessao.json` | Um arquivo simples basta para continuar depois |
| O apito toca em outra linha de execução | A animação não engasga |

## Como rodar

Precisa do [uv](https://docs.astral.sh/uv/) e de Python 3.11 ou mais novo.

```bash
git clone https://github.com/ArthurFigg/timer-estudo.git
cd timer-estudo
uv sync
uv run timer-estudo
```

No Windows, `uvw run timer-estudo` abre sem a janela do terminal.

A versão anterior, em tkinter, abre com `uv run timer-estudo-antigo`.

## Testes

```bash
uv run pytest
```

132 testes. Cobrem a regra do tempo, o salvamento, as cenas e a interface, sem abrir janela.

## Limites

- Fechar o app durante o estudo não para o relógio: o tempo fechado conta como estudo.
- O apito só funciona no Windows.
- Guarda uma sessão por vez. Não há histórico.

<details>
<summary>Pastas e como criar uma cena</summary>

| Pasta ou arquivo | O que tem |
|---|---|
| `timer_estudo/sessao.py` | Regra de estudo, pausa, saldo e fim |
| `timer_estudo/repositorio.py` | Salvar e carregar a sessão |
| `timer_estudo/animacoes/` | Cenas em pixel art |
| `timer_estudo/interface/` | Telas de início, sessão e fim |
| `web/index.html` | Versão em página web |

Uma cena é uma classe com `nome` e `desenhar(tela, progresso, tempo, noite)`. Ela é registrada em `timer_estudo/animacoes/catalogo.py`.

</details>

---

<sub><a href="https://github.com/ArthurFigg">ver o perfil</a></sub>
