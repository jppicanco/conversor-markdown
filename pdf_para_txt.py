"""
PDF para TXT - Conversor Simples
Converte vários arquivos PDF em um único arquivo TXT.

Como usar:
1. Execute este arquivo (duplo clique ou: python pdf_para_txt.py)
2. Clique em "Adicionar PDFs" e selecione os arquivos
3. Clique em "Converter para TXT"
4. Escolha onde salvar o arquivo TXT final
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import sys
import threading

# ── Verificar se pymupdf está instalado ──────────────────────────────
try:
    import pymupdf  # PyMuPDF (versão moderna)
except ImportError:
    try:
        import fitz as pymupdf  # PyMuPDF (nome antigo)
    except ImportError:
        # Se não encontrar, tenta instalar automaticamente
        import subprocess
        print("Instalando biblioteca necessária (pymupdf)...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pymupdf"])
        import pymupdf


class ConversorPDF:
    def __init__(self):
        self.janela = tk.Tk()
        self.janela.title("PDF para TXT - Conversor")
        self.janela.geometry("700x520")
        self.janela.resizable(True, True)
        self.janela.configure(bg="#f0f0f0")

        self.arquivos_pdf = []

        self._criar_interface()
        self.janela.mainloop()

    def _criar_interface(self):
        # ── Título ────────────────────────────────────────────────
        titulo = tk.Label(
            self.janela,
            text="Conversor de PDF para TXT",
            font=("Segoe UI", 16, "bold"),
            bg="#f0f0f0",
            fg="#333",
        )
        titulo.pack(pady=(15, 5))

        subtitulo = tk.Label(
            self.janela,
            text="Junte vários PDFs em um único arquivo de texto",
            font=("Segoe UI", 10),
            bg="#f0f0f0",
            fg="#666",
        )
        subtitulo.pack(pady=(0, 10))

        # ── Frame de botões ───────────────────────────────────────
        frame_botoes = tk.Frame(self.janela, bg="#f0f0f0")
        frame_botoes.pack(fill="x", padx=20, pady=5)

        btn_adicionar = tk.Button(
            frame_botoes,
            text="Adicionar PDFs",
            command=self._adicionar_pdfs,
            font=("Segoe UI", 11),
            bg="#4CAF50",
            fg="white",
            padx=15,
            pady=5,
            cursor="hand2",
        )
        btn_adicionar.pack(side="left", padx=(0, 5))

        btn_remover = tk.Button(
            frame_botoes,
            text="Remover Selecionado",
            command=self._remover_selecionado,
            font=("Segoe UI", 11),
            bg="#f44336",
            fg="white",
            padx=15,
            pady=5,
            cursor="hand2",
        )
        btn_remover.pack(side="left", padx=5)

        btn_limpar = tk.Button(
            frame_botoes,
            text="Limpar Tudo",
            command=self._limpar_lista,
            font=("Segoe UI", 11),
            bg="#9E9E9E",
            fg="white",
            padx=15,
            pady=5,
            cursor="hand2",
        )
        btn_limpar.pack(side="left", padx=5)

        # ── Botões de reordenar ───────────────────────────────────
        frame_ordem = tk.Frame(self.janela, bg="#f0f0f0")
        frame_ordem.pack(fill="x", padx=20, pady=5)

        btn_subir = tk.Button(
            frame_ordem,
            text="Subir",
            command=self._mover_cima,
            font=("Segoe UI", 10),
            padx=10,
            pady=2,
            cursor="hand2",
        )
        btn_subir.pack(side="left", padx=(0, 5))

        btn_descer = tk.Button(
            frame_ordem,
            text="Descer",
            command=self._mover_baixo,
            font=("Segoe UI", 10),
            padx=10,
            pady=2,
            cursor="hand2",
        )
        btn_descer.pack(side="left", padx=5)

        self.label_contagem = tk.Label(
            frame_ordem,
            text="0 arquivos na lista",
            font=("Segoe UI", 10),
            bg="#f0f0f0",
            fg="#666",
        )
        self.label_contagem.pack(side="right")

        # ── Lista de arquivos ─────────────────────────────────────
        frame_lista = tk.Frame(self.janela, bg="#f0f0f0")
        frame_lista.pack(fill="both", expand=True, padx=20, pady=5)

        scrollbar = tk.Scrollbar(frame_lista)
        scrollbar.pack(side="right", fill="y")

        self.lista = tk.Listbox(
            frame_lista,
            font=("Segoe UI", 10),
            selectmode="single",
            yscrollcommand=scrollbar.set,
            bg="white",
            selectbackground="#2196F3",
            selectforeground="white",
        )
        self.lista.pack(fill="both", expand=True)
        scrollbar.config(command=self.lista.yview)

        # ── Separador ────────────────────────────────────────────
        self.label_separador = tk.Label(
            self.janela,
            text="Separador entre documentos:",
            font=("Segoe UI", 10),
            bg="#f0f0f0",
            fg="#333",
        )
        self.label_separador.pack(anchor="w", padx=20, pady=(10, 0))

        frame_sep = tk.Frame(self.janela, bg="#f0f0f0")
        frame_sep.pack(fill="x", padx=20, pady=(2, 5))

        self.separador_var = tk.StringVar(value="linha")
        tk.Radiobutton(
            frame_sep, text="Linha separadora (---)", variable=self.separador_var,
            value="linha", bg="#f0f0f0", font=("Segoe UI", 9),
        ).pack(side="left", padx=(0, 15))
        tk.Radiobutton(
            frame_sep, text="Apenas nome do arquivo", variable=self.separador_var,
            value="nome", bg="#f0f0f0", font=("Segoe UI", 9),
        ).pack(side="left", padx=(0, 15))
        tk.Radiobutton(
            frame_sep, text="Página em branco", variable=self.separador_var,
            value="branco", bg="#f0f0f0", font=("Segoe UI", 9),
        ).pack(side="left")

        # ── Barra de progresso ────────────────────────────────────
        self.progresso = ttk.Progressbar(
            self.janela, mode="determinate", length=400
        )
        self.progresso.pack(padx=20, pady=(5, 5), fill="x")

        self.label_status = tk.Label(
            self.janela,
            text="Pronto",
            font=("Segoe UI", 9),
            bg="#f0f0f0",
            fg="#666",
        )
        self.label_status.pack()

        # ── Botão principal ───────────────────────────────────────
        self.btn_converter = tk.Button(
            self.janela,
            text="Converter para TXT",
            command=self._iniciar_conversao,
            font=("Segoe UI", 13, "bold"),
            bg="#2196F3",
            fg="white",
            padx=30,
            pady=8,
            cursor="hand2",
        )
        self.btn_converter.pack(pady=(5, 15))

    # ── Funções ───────────────────────────────────────────────────

    def _adicionar_pdfs(self):
        arquivos = filedialog.askopenfilenames(
            title="Selecione os arquivos PDF",
            filetypes=[("Arquivos PDF", "*.pdf")],
        )
        for arq in arquivos:
            if arq not in self.arquivos_pdf:
                self.arquivos_pdf.append(arq)
                nome = os.path.basename(arq)
                self.lista.insert("end", nome)
        self._atualizar_contagem()

    def _remover_selecionado(self):
        selecao = self.lista.curselection()
        if selecao:
            idx = selecao[0]
            self.lista.delete(idx)
            self.arquivos_pdf.pop(idx)
            self._atualizar_contagem()

    def _limpar_lista(self):
        self.lista.delete(0, "end")
        self.arquivos_pdf.clear()
        self._atualizar_contagem()

    def _mover_cima(self):
        selecao = self.lista.curselection()
        if selecao and selecao[0] > 0:
            idx = selecao[0]
            # Trocar na lista interna
            self.arquivos_pdf[idx], self.arquivos_pdf[idx - 1] = (
                self.arquivos_pdf[idx - 1],
                self.arquivos_pdf[idx],
            )
            # Trocar na listbox
            texto = self.lista.get(idx)
            self.lista.delete(idx)
            self.lista.insert(idx - 1, texto)
            self.lista.selection_set(idx - 1)

    def _mover_baixo(self):
        selecao = self.lista.curselection()
        if selecao and selecao[0] < self.lista.size() - 1:
            idx = selecao[0]
            self.arquivos_pdf[idx], self.arquivos_pdf[idx + 1] = (
                self.arquivos_pdf[idx + 1],
                self.arquivos_pdf[idx],
            )
            texto = self.lista.get(idx)
            self.lista.delete(idx)
            self.lista.insert(idx + 1, texto)
            self.lista.selection_set(idx + 1)

    def _atualizar_contagem(self):
        n = len(self.arquivos_pdf)
        if n == 0:
            self.label_contagem.config(text="0 arquivos na lista")
        elif n == 1:
            self.label_contagem.config(text="1 arquivo na lista")
        else:
            self.label_contagem.config(text=f"{n} arquivos na lista")

    def _fazer_separador(self, nome_arquivo):
        tipo = self.separador_var.get()
        if tipo == "linha":
            return f"\n{'='*60}\n  {nome_arquivo}\n{'='*60}\n\n"
        elif tipo == "nome":
            return f"\n[{nome_arquivo}]\n\n"
        else:  # branco
            return f"\n\n\n\n\n"

    def _iniciar_conversao(self):
        if not self.arquivos_pdf:
            messagebox.showwarning("Aviso", "Adicione pelo menos um arquivo PDF.")
            return

        caminho_saida = filedialog.asksaveasfilename(
            title="Salvar arquivo TXT como",
            defaultextension=".txt",
            filetypes=[("Arquivo de Texto", "*.txt")],
            initialfile="documentos_unidos.txt",
        )

        if not caminho_saida:
            return

        # Desabilitar botão durante conversão
        self.btn_converter.config(state="disabled", text="Convertendo...")

        # Rodar em thread separada para não travar a interface
        thread = threading.Thread(
            target=self._converter, args=(caminho_saida,), daemon=True
        )
        thread.start()

    def _converter(self, caminho_saida):
        total = len(self.arquivos_pdf)
        self.progresso["value"] = 0
        self.progresso["maximum"] = total
        textos = []
        erros = []

        for i, pdf_path in enumerate(self.arquivos_pdf):
            nome = os.path.basename(pdf_path)
            self.label_status.config(text=f"Convertendo: {nome} ({i+1}/{total})")
            self.janela.update_idletasks()

            try:
                doc = pymupdf.open(pdf_path)
                texto_pdf = ""
                for pagina in doc:
                    texto_pdf += pagina.get_text()
                doc.close()

                # Adicionar separador + texto
                if i > 0 or self.separador_var.get() != "branco":
                    if i > 0:
                        textos.append(self._fazer_separador(nome))
                    else:
                        if self.separador_var.get() == "linha":
                            textos.append(
                                f"{'='*60}\n  {nome}\n{'='*60}\n\n"
                            )
                        elif self.separador_var.get() == "nome":
                            textos.append(f"[{nome}]\n\n")

                textos.append(texto_pdf.strip())

            except Exception as e:
                erros.append(f"{nome}: {str(e)}")

            self.progresso["value"] = i + 1
            self.janela.update_idletasks()

        # Salvar arquivo
        try:
            texto_final = "\n".join(textos)
            with open(caminho_saida, "w", encoding="utf-8") as f:
                f.write(texto_final)

            self.label_status.config(text="Concluído!")

            msg = f"Arquivo salvo com sucesso!\n\n{caminho_saida}"
            if erros:
                msg += f"\n\nErros em {len(erros)} arquivo(s):\n" + "\n".join(erros)

            # Tamanho do arquivo gerado
            tamanho = os.path.getsize(caminho_saida)
            if tamanho > 1_000_000:
                tamanho_str = f"{tamanho / 1_000_000:.1f} MB"
            else:
                tamanho_str = f"{tamanho / 1_000:.1f} KB"
            msg += f"\n\nTamanho: {tamanho_str}"

            messagebox.showinfo("Sucesso", msg)

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar arquivo:\n{str(e)}")

        # Reabilitar botão
        self.btn_converter.config(state="normal", text="Converter para TXT")


# ── Iniciar o programa ───────────────────────────────────────────────
if __name__ == "__main__":
    ConversorPDF()
