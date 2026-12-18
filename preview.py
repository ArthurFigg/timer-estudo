"""DESCARTÁVEL: só para ver a animação antes do app novo existir. Apagar depois.

uv run preview.py  ·  espaço = pausa  ·  Tab = troca de animação  ·  R = recomeça  ·  Esc = sai
A sessão inteira passa em 40 segundos. Estique a janela à vontade.
"""

import pygame

from timer_estudo.animacoes import CATALOGO, Transicao, criar, resolucao_cena

DURACAO = 40

pygame.init()
janela = pygame.display.set_mode((360, 240), pygame.RESIZABLE)
pygame.display.set_caption("Prévia da animação (descartável)")
relogio = pygame.time.Clock()
chaves = list(CATALOGO)
indice = 0
cena = criar(chaves[indice], semente=7)
noite = Transicao(duracao=2.5)
progresso, tempo, pausado = 0.0, 0.0, False

while True:
    dt = relogio.tick(60) / 1000
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT or (
            evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE
        ):
            raise SystemExit
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_SPACE:
            pausado = not pausado
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_r:
            progresso = 0.0
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_TAB:
            indice = (indice + 1) % len(chaves)
            cena, progresso = criar(chaves[indice], semente=7), 0.0
    tempo += dt
    if not pausado:
        progresso = min(1.0, progresso + dt / DURACAO)
    tela = pygame.Surface(resolucao_cena(*janela.get_size()))
    cena.desenhar(tela, progresso, tempo, noite.avancar(1 if pausado else 0, dt))
    janela.blit(pygame.transform.scale(tela, janela.get_size()), (0, 0))
    pygame.display.flip()
