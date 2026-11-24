import logging
import tkinter as tk
from tkinter import messagebox

from timer_estudo import repositorio
from timer_estudo.excecoes import SemSaldoDePausa
from timer_estudo.sessao import Evento, Modo, Sessao

log = logging.getLogger(__name__)

FUNDO, TINTA, VERMELHO, CINZA, TRILHO = (
    "#ffffff",
    "#111111",
    "#e4002b",
    "#8a8a8a",
    "#e3e3e3",
)
FONTE = "Segoe UI"
INTERVALO_MS = 250


def formatar(segundos: float) -> str:
    s = max(0, round(segundos))
    h, m, x = s // 3600, s % 3600 // 60, s % 60
    return f"{h}:{m:02d}:{x:02d}" if h else f"{m:02d}:{x:02d}"


def bip(vezes: int) -> None:
    try:
        import winsound

        for _ in range(vezes):
            winsound.Beep(880, 250)
    except (ImportError, RuntimeError):
        log.info("Som indisponível neste sistema.")


class Barra(tk.Canvas):
    """Barra de progresso simples; o ttk.Progressbar não aceita cor no Windows."""

    def __init__(self, pai: tk.Widget, cor: str) -> None:
        super().__init__(pai, height=10, bg=TRILHO, highlightthickness=0)
        self.cor = cor

    def definir(self, fracao: float) -> None:
        self.delete("all")
        largura = self.winfo_width() * max(0.0, min(1.0, fracao))
        self.create_rectangle(0, 0, largura, 10, fill=self.cor, width=0)


class AppTimer:
    def __init__(self, raiz: tk.Tk) -> None:
        self.raiz = raiz
        self.sessao = repositorio.carregar()
        if self.sessao and self.sessao.modo is Modo.FIM:
            self.sessao = None
        self.topo = tk.BooleanVar(value=True)
        self._configurar_raiz()
        self.tela_config = self._montar_config()
        self.tela_sessao = self._montar_sessao()
        self.tela_fim = self._montar_fim()
        self._mostrar()
        self._tique()

    def _configurar_raiz(self) -> None:
        self.raiz.title("Timer de estudo")
        self.raiz.geometry("270x210")
        self.raiz.minsize(230, 190)
        self.raiz.configure(bg=FUNDO)
        self.raiz.attributes("-topmost", True)
        self.raiz.protocol("WM_DELETE_WINDOW", self._fechar)

    def _rotulo(self, pai, texto="", tamanho=10, peso="normal", cor=TINTA):
        return tk.Label(pai, text=texto, bg=FUNDO, fg=cor, font=(FONTE, tamanho, peso))

    def _botao(self, pai, texto, comando, cor=TINTA):
        return tk.Button(
            pai,
            text=texto,
            command=comando,
            bg=cor,
            fg=FUNDO,
            relief="flat",
            activebackground=cor,
            activeforeground=FUNDO,
            font=(FONTE, 10, "bold"),
            cursor="hand2",
            padx=10,
            pady=4,
        )

    def _montar_config(self) -> tk.Frame:
        tela = tk.Frame(self.raiz, bg=FUNDO, padx=14, pady=10)
        self._rotulo(tela, "Nova sessão", 13, "bold").pack(anchor="w")
        self.campo_estudo = self._campo(tela, "Estudo hoje (min)", 90, 1, 720)
        self.campo_pausa = self._campo(tela, "Saldo de pausa (min)", 15, 0, 240)
        tk.Checkbutton(
            tela,
            text="Sempre por cima",
            variable=self.topo,
            bg=FUNDO,
            activebackground=FUNDO,
            command=self._aplicar_topo,
            font=(FONTE, 9),
        ).pack(anchor="w", pady=(6, 0))
        self._botao(tela, "Começar a estudar", self._comecar).pack(
            fill="x", pady=(8, 0)
        )
        return tela

    def _campo(self, pai, texto, padrao, minimo, maximo) -> tk.Spinbox:
        linha = tk.Frame(pai, bg=FUNDO)
        linha.pack(fill="x", pady=(6, 0))
        campo = tk.Spinbox(
            linha, from_=minimo, to=maximo, width=5, font=(FONTE, 11), justify="right"
        )
        campo.delete(0, "end")
        campo.insert(0, str(padrao))
        campo.pack(side="right")  # side=right antes do rótulo que expande
        self._rotulo(linha, texto).pack(side="left", fill="x", expand=True, anchor="w")
        return campo

    def _montar_sessao(self) -> tk.Frame:
        tela = tk.Frame(self.raiz, bg=FUNDO, padx=14, pady=8)
        self.txt_estado = self._rotulo(tela, "Estudando", 10, "bold")
        self.txt_estado.pack(anchor="w")
        self.txt_tempo = self._rotulo(tela, "00:00", 34, "bold")
        self.txt_tempo.pack(anchor="w")
        self.barra_estudo = Barra(tela, TINTA)
        self.barra_estudo.pack(fill="x", pady=(2, 0))
        self.barra_pausa = Barra(tela, VERMELHO)
        self.barra_pausa.pack(fill="x", pady=(4, 0))
        self.txt_info = self._rotulo(tela, "", 9, cor=CINZA)
        self.txt_info.pack(anchor="w", pady=(2, 0))
        linha = tk.Frame(tela, bg=FUNDO)
        linha.pack(fill="x", pady=(6, 0))
        self._botao(linha, "Encerrar", self._encerrar, CINZA).pack(side="right")
        self.bt_alternar = self._botao(linha, "Pausar", self._alternar, VERMELHO)
        self.bt_alternar.pack(side="left", fill="x", expand=True, padx=(0, 6))
        return tela

    def _montar_fim(self) -> tk.Frame:
        tela = tk.Frame(self.raiz, bg=FUNDO, padx=14, pady=12)
        self._rotulo(tela, "Sessão concluída.", 15, "bold").pack(anchor="w")
        self.txt_resumo = self._rotulo(tela, "", 10)
        self.txt_resumo.configure(justify="left")
        self.txt_resumo.pack(anchor="w", pady=(6, 0))
        self._botao(tela, "Nova sessão", self._nova).pack(fill="x", pady=(12, 0))
        return tela

    def _mostrar(self) -> None:
        for tela in (self.tela_config, self.tela_sessao, self.tela_fim):
            tela.pack_forget()
        if self.sessao is None:
            self.tela_config.pack(fill="both", expand=True)
        elif self.sessao.modo is Modo.FIM:
            self._preencher_resumo()
            self.tela_fim.pack(fill="both", expand=True)
        else:
            self.tela_sessao.pack(fill="both", expand=True)

    def _preencher_resumo(self) -> None:
        s = self.sessao
        self.txt_resumo.configure(
            text=f"Estudado: {formatar(s.estudado)}\n"
            f"Pausa usada: {formatar(s.pausa_usada)}\n"
            f"Pausas feitas: {len(s.pausas)}"
        )
        self.raiz.title("Sessão concluída")

    def _aplicar_topo(self) -> None:
        self.raiz.attributes("-topmost", self.topo.get())

    def _ler_minutos(self, campo: tk.Spinbox) -> int:
        try:
            return max(0, int(campo.get()))
        except ValueError:
            return 0

    def _comecar(self) -> None:
        estudo, pausa = (
            self._ler_minutos(self.campo_estudo),
            self._ler_minutos(self.campo_pausa),
        )
        if estudo < 1:
            messagebox.showwarning("Timer", "Escolha pelo menos 1 minuto de estudo.")
            return
        self.sessao = Sessao(meta=estudo * 60, limite_pausa=pausa * 60)
        repositorio.salvar(self.sessao)
        self._mostrar()
        self._desenhar()

    def _alternar(self) -> None:
        try:
            if self.sessao.modo is Modo.ESTUDO:
                self.sessao.pausar()
            else:
                self.sessao.voltar()
        except SemSaldoDePausa:
            return
        repositorio.salvar(self.sessao)
        self._desenhar()

    def _encerrar(self) -> None:
        if not messagebox.askyesno("Timer", "Encerrar agora? O progresso some."):
            return
        self._nova()

    def _nova(self) -> None:
        self.sessao = None
        repositorio.apagar()
        self.raiz.title("Timer de estudo")
        self._mostrar()

    def _tique(self) -> None:
        if self.sessao and self.sessao.modo is not Modo.FIM:
            self._tratar(self.sessao.atualizar())
        self.raiz.after(INTERVALO_MS, self._tique)

    def _tratar(self, evento: Evento) -> None:
        if evento is not Evento.NADA:
            repositorio.salvar(self.sessao)
            self.raiz.deiconify()
            self.raiz.lift()
        if evento is Evento.SALDO_ACABOU:
            bip(2)
        if evento is Evento.CONCLUIDA:
            bip(3)
            self._mostrar()
            return
        self._desenhar()

    def _desenhar(self) -> None:
        s = self.sessao
        pausa = s.modo is Modo.PAUSA
        tempo = formatar(s.saldo_pausa if pausa else s.restante)
        cor = VERMELHO if pausa else TINTA
        self.txt_estado.configure(
            text="Em pausa: volte quando quiser" if pausa else "Estudando", fg=cor
        )
        self.txt_tempo.configure(text=tempo, fg=cor)
        self.barra_estudo.definir(s.estudado / s.meta)
        self.barra_pausa.definir(
            s.saldo_pausa / s.limite_pausa if s.limite_pausa else 0
        )
        self.txt_info.configure(
            text=f"Estudo {formatar(s.estudado)} de {formatar(s.meta)} · "
            f"pausa {formatar(s.saldo_pausa)} · {len(s.pausas)} pausas"
        )
        self._desenhar_botao(pausa)
        self.raiz.title(f"{tempo} · {'Pausa' if pausa else 'Estudo'}")

    def _desenhar_botao(self, pausa: bool) -> None:
        if pausa:
            self.bt_alternar.configure(
                text="Voltar a estudar", bg=TINTA, state="normal"
            )
        elif self.sessao.saldo_pausa <= 0:
            self.bt_alternar.configure(
                text="Sem saldo de pausa", bg=CINZA, state="disabled"
            )
        else:
            self.bt_alternar.configure(text="Pausar", bg=VERMELHO, state="normal")

    def _fechar(self) -> None:
        if self.sessao:
            repositorio.salvar(self.sessao)
        self.raiz.destroy()


def iniciar() -> None:
    logging.basicConfig(level=logging.INFO)
    raiz = tk.Tk()
    AppTimer(raiz)
    raiz.mainloop()


if __name__ == "__main__":
    iniciar()
