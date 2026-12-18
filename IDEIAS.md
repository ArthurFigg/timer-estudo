# Ideias para a próxima versão

> **Feito em 28/11/2026 (v0.2.0)**: animação em pygame com 3 cenas (árvore, pintora, treino). Falta o Arthur usar e aprovar; depois, apagar `janela.py`, o comando `timer-estudo-antigo` e o `preview.py`.

Ideia do Arthur em 24/11/2026.

## Animação que acompanha o estudo

Uma animação na janela que avança conforme o tempo de estudo e **termina junto com a sessão**.

- Exemplos: um broto que cresce até virar árvore; um artista desenhando até terminar o quadro.
- O usuário escolhe a animação entre várias.
- O progresso da animação segue o tempo **estudado** (não o relógio): na pausa, ela para.

## Decidido em 28/11/2026

- Animada como vídeo, não estática. Duas camadas:
  - **Fundo em loop**: mexe sem parar (estilo lofi / pixel art com parallax).
  - **Algo que cresce**: segue o tempo estudado (estilo app Forest).
- Continua em formato app (janela própria, atalho), sem perder suavidade.
  Nunca depender do Claude.
- Tela em **pygame** (Arthur já usou). Regras (`sessao.py`, `repositorio.py`)
  e testes continuam.
- Janela igual a um miniplayer: "sempre no topo" é opção que o usuário liga e
  desliga (como hoje, `janela.py:172`), dá para deixar bem pequena
  ou esticar livremente; a animação acompanha o tamanho.
- Arrastar e deixar a janela onde quiser, igual hoje (janela com a borda
  normal do Windows).
- Janela pequena: só animação + tempo; botões aparecem com o mouse por cima
  (estilo miniplayer do YouTube).
- Pausa: a cena muda, cada animação tem sua versão de pausa. Exemplos (não
  é a lista final): árvore crescendo → anoitece; pessoa pintando → anoitece e
  ela vai dormir; personagem treinando → para para comer.
- Pausa: a cena muda, cada animação tem sua versão de pausa.
  - Árvore crescendo → anoitece.
  - Pessoa pintando → anoitece e ela vai dormir.
  - Lutador treinando (personagem original) → para para comer.
- Referências: buscas `lofi study animation`, `cozy pixel art loop`,
  `Forest app focus timer`, `pixel art parallax background`.

- Sessão: o usuário põe o tempo (ex.: 25 min) e escolhe uma animação; ela
  termina junto com o tempo. Encerrou na metade → a animação é descartada.
  Sem galeria.

- Arte (escolha do Claude, Arthur deixou): pixel art desenhada por código.
  A cena é desenhada numa tela pequena (ex.: 160x120) e ampliada sem borrar
  para o tamanho da janela. Sem arquivo de imagem, nítida em qualquer tamanho.

## Movido da memória em 15/12/2026: timer de estudo (nota projetos-pessoais/project_timer_estudo.md)

App em `C:\Users\Arthur\projetos\timer-estudo` (pygame-ce; atalho do menu Iniciar). GitHub público: https://github.com/ArthurFigg/timer-estudo. Ele usa no dia a dia e gostou ("ficou ótimo"). Versão web como artefato "Timer de estudo", código em `web/index.html`.

**Estado: não guardado aqui, de propósito.** Ver `git status` e `git log` (em 14/12 havia alterações sem commit da v0.2.0, e só 1 commit) e as decisões dele no `IDEIAS.md`. Antes de mexer: perguntar como foi o uso da v0.2.0.

**Regras que ele deu:** o app nunca depende do Claude; animação encerrada na metade é descartada, sem galeria; exemplos dele (Goku etc.) são só exemplo, não pedido. Commit pelo `/git-skill`.

**Why:** projeto pessoal de uso real, pode virar portfólio ([[user-profile]]).

