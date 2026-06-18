"""
Conversor para Markdown — Documentos para IA
Converte PDF, Word, Excel, PowerPoint, HTML, CSV, JSON, XML, EPub e outros
em um único arquivo Markdown, otimizado para uso com Claude e outras IAs.

Como usar:
1. Execute este arquivo (duplo clique ou: python conversor_markdown.py)
2. Clique em "Adicionar Arquivos" e selecione os documentos
3. Clique em "Converter para Markdown"
4. Escolha onde salvar o arquivo .md final
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import sys
import json
import threading


# ── Verificar/instalar dependências automaticamente ──────────────────

def _pip_install(pacote, label=None):
    import subprocess
    print(f"Instalando {label or pacote}...")
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", pacote],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

try:
    import pymupdf  # PyMuPDF (versão moderna)
except ImportError:
    try:
        import fitz as pymupdf  # PyMuPDF (nome antigo)
    except ImportError:
        _pip_install("pymupdf")
        import pymupdf

try:
    from markitdown import MarkItDown
except ImportError:
    _pip_install("markitdown[all]", "markitdown (primeira vez demora ~1 min)...")
    from markitdown import MarkItDown


# ── Identificação e aviso legal ──────────────────────────────────────
AUTOR = "João Paulo G. Picanço"
VERSAO = "beta"

AVISO_LEGAL = """AVISO LEGAL

Este programa foi desenvolvido de forma voluntária e gratuita, com o \
único propósito de auxiliar colegas Defensores e Defensoras Públicas \
na utilização de ferramentas de inteligência artificial.

Trata-se de uma versão beta (em fase de testes), fornecida no estado \
em que se encontra, sem qualquer garantia, expressa ou implícita, de \
funcionamento, exatidão, disponibilidade ou adequação a finalidade \
específica.

O uso é de inteira responsabilidade do usuário. O autor não se \
responsabiliza por eventuais erros, falhas, indisponibilidades, perda \
de dados ou por resultados incorretos ou incompletos gerados pela \
conversão ou pelo reconhecimento de texto (OCR).

Todo o processamento é realizado localmente, no próprio computador, \
sem envio de dados pela internet. Cabe ao usuário observar as normas \
institucionais e a legislação aplicável quanto ao tratamento de \
informações sigilosas ou pessoais.

Ao utilizar este programa, o usuário declara estar ciente e de acordo \
com estas condições."""


# ── Registro do aceite do aviso legal (guardado em %LOCALAPPDATA%) ────
# O termo é exibido apenas na primeira vez; depois o aceite fica salvo.

def _config_path() -> str:
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    pasta = os.path.join(base, "ConversorMarkdown")
    os.makedirs(pasta, exist_ok=True)
    return os.path.join(pasta, "config.json")


def _ja_aceitou() -> bool:
    try:
        with open(_config_path(), encoding="utf-8") as f:
            return json.load(f).get("aviso_aceito") == VERSAO
    except Exception:
        return False


def _salvar_aceite():
    try:
        with open(_config_path(), "w", encoding="utf-8") as f:
            json.dump({"aviso_aceito": VERSAO}, f)
    except Exception:
        pass


# ── Instância global do MarkItDown (offline, sem LLM) ────────────────
_md = MarkItDown(enable_plugins=False)


# ── OCR para PDFs escaneados (RapidOCR, offline, carregado sob demanda) ─
# Só é instanciado quando aparece um PDF sem camada de texto (escaneado),
# porque carregar os modelos de OCR é lento e consome memória.
_ocr_engine = None


def _get_ocr():
    global _ocr_engine
    if _ocr_engine is None:
        try:
            from rapidocr_onnxruntime import RapidOCR
        except ImportError:
            _pip_install("rapidocr-onnxruntime", "OCR (primeira vez demora ~1 min)...")
            from rapidocr_onnxruntime import RapidOCR
        _ocr_engine = RapidOCR()
    return _ocr_engine


def _ocr_pagina(pagina) -> str:
    """Renderiza a página como imagem e extrai o texto via OCR."""
    import io
    import numpy as np
    from PIL import Image

    ocr = _get_ocr()
    pix = pagina.get_pixmap(dpi=200)
    img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
    resultado, _ = ocr(np.array(img))
    if not resultado:
        return ""
    # Ordena as caixas de texto de cima para baixo, depois da esquerda
    # para a direita, para reconstruir a leitura na ordem natural.
    linhas = sorted(resultado, key=lambda it: (round(it[0][0][1] / 12), it[0][0][0]))
    return "\n".join(it[1] for it in linhas)

# Formatos suportados: extensão → rótulo exibido na lista
FORMATOS = {
    ".pdf":  "PDF",
    ".docx": "Word",
    ".doc":  "Word",
    ".xlsx": "Excel",
    ".xls":  "Excel",
    ".pptx": "PowerPoint",
    ".html": "HTML",
    ".htm":  "HTML",
    ".csv":  "CSV",
    ".json": "JSON",
    ".xml":  "XML",
    ".epub": "EPub",
    ".zip":  "ZIP",
}


def _eh_url_youtube(s: str) -> bool:
    s = s.strip().lower()
    return s.startswith("http") and ("youtube.com/watch" in s or "youtu.be/" in s)


def converter_arquivo(caminho: str) -> str:
    """
    Converte um arquivo (ou link do YouTube) para texto em Markdown.

    Links do YouTube têm a legenda/transcrição existente baixada via MarkItDown.
    PDFs usam PyMuPDF para extrair a camada de texto digital. Quando uma
    página não tem texto (PDF escaneado), o OCR (RapidOCR, offline) entra
    automaticamente. Todos os outros formatos usam MarkItDown.
    """
    if _eh_url_youtube(caminho):
        resultado = _md.convert(caminho)
        return (resultado.text_content or "").strip()

    ext = os.path.splitext(caminho)[1].lower()

    if ext == ".pdf":
        doc = pymupdf.open(caminho)
        partes = []
        for pagina in doc:
            texto = pagina.get_text().strip()
            # Página sem camada de texto digital = provavelmente escaneada.
            # Cai no OCR automaticamente.
            if len(texto) < 10:
                texto = _ocr_pagina(pagina).strip()
            if texto:
                partes.append(texto)
        doc.close()
        return "\n\n".join(partes)

    else:
        resultado = _md.convert(caminho)
        return (resultado.text_content or "").strip()


# ── Interface gráfica ─────────────────────────────────────────────────

class ConversorMarkdown:

    def __init__(self):
        self.janela = tk.Tk()
        self.janela.title("Conversor para Markdown — Documentos para IA")
        self.janela.geometry("830x580")
        self.janela.resizable(True, True)
        self.janela.configure(bg="#f0f0f0")

        self.arquivos: list[str] = []

        # Termo de aceite: bloqueia o uso na 1ª vez até o usuário concordar.
        if not _ja_aceitou():
            if not self._tela_de_aceite():
                self.janela.destroy()
                return

        self._criar_interface()
        self.janela.mainloop()

    def _tela_de_aceite(self) -> bool:
        """Exibe o termo na primeira execução. Retorna True se o usuário aceitar."""
        self.janela.withdraw()
        top = tk.Toplevel(self.janela)
        top.title("Termo de uso — Aviso legal")
        top.geometry("640x540")
        top.configure(bg="#f0f0f0")
        top.resizable(False, False)
        top.grab_set()

        tk.Label(
            top, text="Antes de usar, leia e aceite o aviso legal",
            font=("Segoe UI", 12, "bold"), bg="#f0f0f0", fg="#333",
        ).pack(pady=(15, 8))

        caixa = tk.Text(
            top, wrap="word", font=("Segoe UI", 10),
            bg="white", fg="#333", padx=12, pady=12, relief="solid", bd=1,
        )
        caixa.insert("1.0", AVISO_LEGAL)
        caixa.config(state="disabled")
        caixa.pack(fill="both", expand=True, padx=20, pady=8)

        resultado = {"ok": False}

        def concordar():
            resultado["ok"] = True
            _salvar_aceite()
            top.destroy()

        def recusar():
            resultado["ok"] = False
            top.destroy()

        frame = tk.Frame(top, bg="#f0f0f0")
        frame.pack(pady=(4, 16))

        tk.Button(
            frame, text="Li e concordo", command=concordar,
            font=("Segoe UI", 11, "bold"), bg="#4CAF50", fg="white",
            padx=20, pady=6, cursor="hand2",
        ).pack(side="left", padx=8)

        tk.Button(
            frame, text="Não concordo (sair)", command=recusar,
            font=("Segoe UI", 11), bg="#9E9E9E", fg="white",
            padx=20, pady=6, cursor="hand2",
        ).pack(side="left", padx=8)

        top.protocol("WM_DELETE_WINDOW", recusar)
        self.janela.wait_window(top)

        if resultado["ok"]:
            self.janela.deiconify()
        return resultado["ok"]

    # ── Construção da interface ───────────────────────────────────────

    def _criar_interface(self):
        # Título
        tk.Label(
            self.janela,
            text="Conversor para Markdown",
            font=("Segoe UI", 16, "bold"),
            bg="#f0f0f0", fg="#333",
        ).pack(pady=(15, 2))

        tk.Label(
            self.janela,
            text="PDF · Word · Excel · PowerPoint · HTML · CSV · JSON · XML · EPub · ZIP · YouTube",
            font=("Segoe UI", 9),
            bg="#f0f0f0", fg="#888",
        ).pack(pady=(0, 10))

        # Botões de ação
        frame_botoes = tk.Frame(self.janela, bg="#f0f0f0")
        frame_botoes.pack(fill="x", padx=20, pady=5)

        tk.Button(
            frame_botoes, text="Adicionar Arquivos",
            command=self._adicionar_arquivos,
            font=("Segoe UI", 11), bg="#4CAF50", fg="white",
            padx=15, pady=5, cursor="hand2",
        ).pack(side="left", padx=(0, 5))

        tk.Button(
            frame_botoes, text="Adicionar Pasta",
            command=self._adicionar_pasta,
            font=("Segoe UI", 11), bg="#2E7D32", fg="white",
            padx=15, pady=5, cursor="hand2",
        ).pack(side="left", padx=5)

        tk.Button(
            frame_botoes, text="Remover Selecionado",
            command=self._remover_selecionado,
            font=("Segoe UI", 11), bg="#f44336", fg="white",
            padx=15, pady=5, cursor="hand2",
        ).pack(side="left", padx=5)

        tk.Button(
            frame_botoes, text="Limpar Tudo",
            command=self._limpar_lista,
            font=("Segoe UI", 11), bg="#9E9E9E", fg="white",
            padx=15, pady=5, cursor="hand2",
        ).pack(side="left", padx=5)

        # Reordenação
        frame_ordem = tk.Frame(self.janela, bg="#f0f0f0")
        frame_ordem.pack(fill="x", padx=20, pady=5)

        tk.Button(
            frame_ordem, text="▲ Subir", command=self._mover_cima,
            font=("Segoe UI", 10), padx=10, pady=2, cursor="hand2",
        ).pack(side="left", padx=(0, 5))

        tk.Button(
            frame_ordem, text="▼ Descer", command=self._mover_baixo,
            font=("Segoe UI", 10), padx=10, pady=2, cursor="hand2",
        ).pack(side="left", padx=5)

        self.label_contagem = tk.Label(
            frame_ordem, text="0 arquivos na lista",
            font=("Segoe UI", 10), bg="#f0f0f0", fg="#666",
        )
        self.label_contagem.pack(side="right")

        # Campo para adicionar link do YouTube
        frame_yt = tk.Frame(self.janela, bg="#f0f0f0")
        frame_yt.pack(fill="x", padx=20, pady=(0, 5))

        tk.Label(
            frame_yt, text="Link do YouTube:",
            font=("Segoe UI", 9), bg="#f0f0f0", fg="#333",
        ).pack(side="left", padx=(0, 5))

        self.entry_youtube = tk.Entry(frame_yt, font=("Segoe UI", 9))
        self.entry_youtube.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.entry_youtube.bind("<Return>", lambda _e: self._adicionar_youtube())

        tk.Button(
            frame_yt, text="Adicionar link", command=self._adicionar_youtube,
            font=("Segoe UI", 9), bg="#C62828", fg="white",
            padx=8, pady=2, cursor="hand2",
        ).pack(side="left")

        # Lista de arquivos
        frame_lista = tk.Frame(self.janela, bg="#f0f0f0")
        frame_lista.pack(fill="both", expand=True, padx=20, pady=5)

        scrollbar = tk.Scrollbar(frame_lista)
        scrollbar.pack(side="right", fill="y")

        self.lista = tk.Listbox(
            frame_lista,
            font=("Segoe UI", 10), selectmode="single",
            yscrollcommand=scrollbar.set,
            bg="white", selectbackground="#2196F3", selectforeground="white",
        )
        self.lista.pack(fill="both", expand=True)
        scrollbar.config(command=self.lista.yview)

        # Opções de separador
        tk.Label(
            self.janela, text="Separador entre documentos:",
            font=("Segoe UI", 10), bg="#f0f0f0", fg="#333",
        ).pack(anchor="w", padx=20, pady=(10, 0))

        frame_sep = tk.Frame(self.janela, bg="#f0f0f0")
        frame_sep.pack(fill="x", padx=20, pady=(2, 5))

        self.separador_var = tk.StringVar(value="heading")

        tk.Radiobutton(
            frame_sep, text="Título Markdown (## nome)",
            variable=self.separador_var, value="heading",
            bg="#f0f0f0", font=("Segoe UI", 9),
        ).pack(side="left", padx=(0, 15))

        tk.Radiobutton(
            frame_sep, text="Linha horizontal (---)",
            variable=self.separador_var, value="linha",
            bg="#f0f0f0", font=("Segoe UI", 9),
        ).pack(side="left", padx=(0, 15))

        tk.Radiobutton(
            frame_sep, text="Apenas nome do arquivo",
            variable=self.separador_var, value="nome",
            bg="#f0f0f0", font=("Segoe UI", 9),
        ).pack(side="left")

        # Barra de progresso
        self.progresso = ttk.Progressbar(
            self.janela, mode="determinate", length=400
        )
        self.progresso.pack(padx=20, pady=(5, 3), fill="x")

        self.label_status = tk.Label(
            self.janela, text="Pronto",
            font=("Segoe UI", 9), bg="#f0f0f0", fg="#666",
        )
        self.label_status.pack()

        # Botão principal
        self.btn_converter = tk.Button(
            self.janela,
            text="Converter para Markdown",
            command=self._iniciar_conversao,
            font=("Segoe UI", 13, "bold"),
            bg="#2196F3", fg="white", padx=30, pady=8, cursor="hand2",
        )
        self.btn_converter.pack(pady=(5, 8))

        # Rodapé: crédito do autor + aviso legal
        frame_rodape = tk.Frame(self.janela, bg="#f0f0f0")
        frame_rodape.pack(pady=(0, 10))

        tk.Label(
            frame_rodape,
            text=f"Criado por {AUTOR}  ·  Versão {VERSAO} — uso por conta e risco",
            font=("Segoe UI", 8), bg="#f0f0f0", fg="#999",
        ).pack(side="left")

        link_aviso = tk.Label(
            frame_rodape, text="  ·  Aviso legal",
            font=("Segoe UI", 8, "underline"), bg="#f0f0f0", fg="#2196F3",
            cursor="hand2",
        )
        link_aviso.pack(side="left")
        link_aviso.bind("<Button-1>", lambda _e: self._mostrar_aviso_legal())

    def _mostrar_aviso_legal(self):
        messagebox.showinfo("Aviso legal", AVISO_LEGAL)

    # ── Ações ─────────────────────────────────────────────────────────

    def _adicionar_arquivos(self):
        exts = " ".join(f"*{e}" for e in FORMATOS)
        tipos = [
            ("Todos os suportados", exts),
            ("PDF",         "*.pdf"),
            ("Word",        "*.docx *.doc"),
            ("Excel",       "*.xlsx *.xls"),
            ("PowerPoint",  "*.pptx"),
            ("HTML",        "*.html *.htm"),
            ("Outros",      "*.csv *.json *.xml *.epub *.zip"),
        ]
        arquivos = filedialog.askopenfilenames(
            title="Selecione os arquivos",
            filetypes=tipos,
        )
        for arq in arquivos:
            self._incluir_arquivo(arq)
        self._atualizar_contagem()

    def _incluir_arquivo(self, arq: str) -> bool:
        """Adiciona um arquivo à lista, se for compatível e ainda não estiver nela."""
        ext = os.path.splitext(arq)[1].lower()
        if arq not in self.arquivos and ext in FORMATOS:
            self.arquivos.append(arq)
            self.lista.insert("end", f"[{FORMATOS[ext]}]  {os.path.basename(arq)}")
            return True
        return False

    def _adicionar_youtube(self):
        url = self.entry_youtube.get().strip()
        if not url:
            return
        if not _eh_url_youtube(url):
            messagebox.showwarning(
                "Link inválido",
                "Cole um link de vídeo do YouTube, por exemplo:\n"
                "https://www.youtube.com/watch?v=...",
            )
            return
        if url not in self.arquivos:
            self.arquivos.append(url)
            self.lista.insert("end", f"[YouTube]  {url}")
        self.entry_youtube.delete(0, "end")
        self._atualizar_contagem()

    def _adicionar_pasta(self):
        pasta = filedialog.askdirectory(title="Selecione a pasta")
        if not pasta:
            return

        incluir_sub = messagebox.askyesno(
            "Subpastas",
            "Incluir também os arquivos das subpastas?",
        )

        encontrados = 0
        if incluir_sub:
            for raiz, _dirs, nomes in os.walk(pasta):
                for nome in sorted(nomes):
                    if self._incluir_arquivo(os.path.join(raiz, nome)):
                        encontrados += 1
        else:
            for nome in sorted(os.listdir(pasta)):
                caminho = os.path.join(pasta, nome)
                if os.path.isfile(caminho) and self._incluir_arquivo(caminho):
                    encontrados += 1

        self._atualizar_contagem()
        if encontrados == 0:
            messagebox.showinfo(
                "Nada encontrado",
                "Nenhum arquivo compatível foi encontrado nessa pasta.",
            )

    def _remover_selecionado(self):
        sel = self.lista.curselection()
        if sel:
            idx = sel[0]
            self.lista.delete(idx)
            self.arquivos.pop(idx)
            self._atualizar_contagem()

    def _limpar_lista(self):
        self.lista.delete(0, "end")
        self.arquivos.clear()
        self._atualizar_contagem()

    def _mover_cima(self):
        sel = self.lista.curselection()
        if sel and sel[0] > 0:
            idx = sel[0]
            self.arquivos[idx], self.arquivos[idx - 1] = (
                self.arquivos[idx - 1], self.arquivos[idx],
            )
            texto = self.lista.get(idx)
            self.lista.delete(idx)
            self.lista.insert(idx - 1, texto)
            self.lista.selection_set(idx - 1)

    def _mover_baixo(self):
        sel = self.lista.curselection()
        if sel and sel[0] < self.lista.size() - 1:
            idx = sel[0]
            self.arquivos[idx], self.arquivos[idx + 1] = (
                self.arquivos[idx + 1], self.arquivos[idx],
            )
            texto = self.lista.get(idx)
            self.lista.delete(idx)
            self.lista.insert(idx + 1, texto)
            self.lista.selection_set(idx + 1)

    def _atualizar_contagem(self):
        n = len(self.arquivos)
        if n == 0:
            texto = "0 arquivos na lista"
        elif n == 1:
            texto = "1 arquivo na lista"
        else:
            texto = f"{n} arquivos na lista"
        self.label_contagem.config(text=texto)

    def _fazer_separador(self, nome: str, primeiro: bool) -> str:
        tipo = self.separador_var.get()
        prefixo = "" if primeiro else "\n\n"
        if tipo == "heading":
            return f"{prefixo}## {nome}\n\n"
        elif tipo == "linha":
            return f"{prefixo}---\n*{nome}*\n\n"
        else:  # nome
            return f"{prefixo}[{nome}]\n\n"

    def _iniciar_conversao(self):
        if not self.arquivos:
            messagebox.showwarning("Aviso", "Adicione pelo menos um arquivo.")
            return

        caminho_saida = filedialog.asksaveasfilename(
            title="Salvar Markdown como",
            defaultextension=".md",
            filetypes=[
                ("Markdown", "*.md"),
                ("Texto",    "*.txt"),
            ],
            initialfile="documentos.md",
        )
        if not caminho_saida:
            return

        self.btn_converter.config(state="disabled", text="Convertendo...")
        threading.Thread(
            target=self._converter, args=(caminho_saida,), daemon=True
        ).start()

    def _converter(self, caminho_saida: str):
        total = len(self.arquivos)
        self.progresso["value"] = 0
        self.progresso["maximum"] = total
        partes: list[str] = []
        erros: list[str] = []

        for i, caminho in enumerate(self.arquivos):
            nome = caminho if _eh_url_youtube(caminho) else os.path.basename(caminho)
            self.label_status.config(
                text=f"Convertendo: {nome} ({i + 1}/{total})"
            )
            self.janela.update_idletasks()

            try:
                sep = self._fazer_separador(nome, primeiro=(i == 0))
                texto = converter_arquivo(caminho)
                partes.append(sep + texto)
            except Exception as e:
                erros.append(f"{nome}: {e}")

            self.progresso["value"] = i + 1
            self.janela.update_idletasks()

        # Salvar
        try:
            texto_final = "\n".join(partes)
            with open(caminho_saida, "w", encoding="utf-8") as f:
                f.write(texto_final)

            self.label_status.config(text="Concluído!")

            tamanho = os.path.getsize(caminho_saida)
            tam_str = (
                f"{tamanho / 1_000_000:.1f} MB"
                if tamanho > 1_000_000
                else f"{tamanho / 1_000:.1f} KB"
            )

            msg = f"Arquivo salvo com sucesso!\n\n{caminho_saida}\nTamanho: {tam_str}"
            if erros:
                msg += f"\n\nErros em {len(erros)} arquivo(s):\n" + "\n".join(erros)

            messagebox.showinfo("Concluído", msg)

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar:\n{e}")

        self.btn_converter.config(
            state="normal", text="Converter para Markdown"
        )


# ── Ponto de entrada ─────────────────────────────────────────────────
if __name__ == "__main__":
    ConversorMarkdown()
