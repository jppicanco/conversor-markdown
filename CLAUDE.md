# Conversor de Documentos para Markdown

Ferramenta desktop (GUI tkinter, Python, Windows) que converte documentos de vários
formatos em um **único arquivo Markdown** otimizado para alimentar IAs (Claude, GPT etc.).

O projeto nasceu como `PDFTXT` (só PDF → TXT) e está evoluindo para um **conversor
geral de arquivos → Markdown**. Localização: `E:\PDFTXT\`.

> Origem: a versão multi-formato foi prototipada no Cowork e trazida para cá em 18/06/2026.

---

## Arquivos

| Arquivo | Papel | Status |
|---|---|---|
| `conversor_markdown.py` | **Programa principal** — multi-formato, saída `.md` | ✅ funcional |
| `pdf_para_txt.py` | Script original (só PDF → TXT), mantido como backup | ✅ intacto |
| `COMO_USAR.txt` | Instruções para o usuário final | atualizado |
| `CONTEXTO_PROJETO.md` | Histórico/decisões da migração do Cowork | referência |

`conversor_markdown.py` é a evolução de `pdf_para_txt.py`; o original fica como
fallback para quem quiser só TXT de PDFs.

---

## Como funciona

- **PDF** → extração via **PyMuPDF** (`pagina.get_text()`). Se a página não tem texto
  digital (`len(texto) < 10`), cai automaticamente no **OCR via RapidOCR** (offline,
  modelos ONNX). Ver `_get_ocr()` / `_ocr_pagina()` em `conversor_markdown.py`.
- **Todos os outros formatos** → **MarkItDown** da Microsoft (`MarkItDown(enable_plugins=False)`,
  offline, sem LLM).
- A GUI roda a conversão numa **thread separada** (não trava), mostra barra de progresso
  e relatório de erros por arquivo no final.
- Saída: um único `.md` (ou `.txt`) com todos os documentos concatenados, separados por
  título Markdown `## nome` (padrão), linha horizontal `---`, ou só `[nome]`.

### Núcleo da conversão (`conversor_markdown.py`)
```python
def converter_arquivo(caminho: str) -> str:
    ext = os.path.splitext(caminho)[1].lower()
    if ext == ".pdf":
        doc = pymupdf.open(caminho)
        partes = [p.get_text().strip() for p in doc if p.get_text().strip()]
        doc.close()
        return "\n\n".join(partes)
    else:
        return (_md.convert(caminho).text_content or "").strip()
```

### Formatos suportados
PDF · Word (`.docx`, `.doc`) · Excel (`.xlsx`, `.xls`) · PowerPoint (`.pptx`) ·
HTML (`.html`, `.htm`) · CSV · JSON · XML · EPub · ZIP · **YouTube** (campo de URL na GUI,
baixa a legenda existente do vídeo via `_md.convert(url)`; ver `_eh_url_youtube()`).

**Áudio (transcrição):** as libs do MarkItDown (`speech_recognition`) ficam embutidas, mas
a função **não está exposta na GUI** (decisão de 18/06/2026). Motivo: o MarkItDown transcreve
áudio via `recognizer.recognize_google()` — **online, manda o áudio pro Google** (inviável
para audiências sigilosas) e corta em ~1 min. Próximo passo para áudio: integrar **Whisper
local** (offline, sigiloso). Não usar a transcrição do MarkItDown para conteúdo sigiloso.

---

## Ambiente / dependências

- **Python 3.13** (testado em 3.13.13)
- `pymupdf` (PyMuPDF) — extração de PDF
- `markitdown[all]` (markitdown 0.1.6) — todos os outros formatos
- `rapidocr-onnxruntime` (1.2.3) — OCR offline para PDF escaneado
- `youtube-transcript-api` **≥ 1.2.4** — legenda do YouTube. ⚠️ O `markitdown[all]` fixa a
  **1.0.3, que está QUEBRADA** (YouTube mudou o formato → `ParseError`). Sempre rodar
  `pip install -U youtube-transcript-api` antes de empacotar, senão o YouTube não funciona.
- `pyinstaller` (6.21.0) — gera o `.exe` para distribuição

As três primeiras são instaladas automaticamente na 1ª execução via `subprocess + pip`.
Todas **já estão instaladas** nesta máquina (validado em 18/06/2026).

> Observação: instalar `markitdown[all]` atualizou `pillow` para 12.x, gerando um aviso
> de conflito com `streamlit` de outro projeto. Não afeta este conversor.

---

## Como rodar

```
python conversor_markdown.py
```
(ou duplo clique no arquivo). Adicionar arquivos → ordenar → escolher separador →
"Converter para Markdown" → salvar o `.md`.

---

## Usar como biblioteca em outro projeto

A função `converter_arquivo()` é independente da GUI e pode ser importada:

```python
from conversor_markdown import converter_arquivo
texto_md = converter_arquivo("relatorio.pdf")
```
Para evitar abrir a GUI ao importar, o ponto de entrada já está protegido por
`if __name__ == "__main__":`.

---

## Empacotamento / distribuição (`distribuicao/`)

Para distribuir a usuários leigos (defensores), o programa é empacotado como `.exe`
único com PyInstaller, **com OCR embutido** (não exige Python nem nada instalado):

```
python -m PyInstaller --onefile --windowed --name Conversor_Markdown --noupx \
  --collect-all rapidocr_onnxruntime --collect-all markitdown \
  --collect-all magika --collect-all onnxruntime \
  --collect-all youtube_transcript_api --collect-data pymupdf \
  --exclude-module torch --exclude-module torchvision --exclude-module torchaudio \
  --exclude-module transformers --exclude-module bitsandbytes --exclude-module accelerate \
  --exclude-module tensorflow --exclude-module keras --exclude-module jax --exclude-module flax \
  --exclude-module numba --exclude-module llvmlite --exclude-module ctranslate2 \
  --exclude-module pyarrow --exclude-module faster_whisper \
  --exclude-module azure --exclude-module msal --exclude-module msal_extensions \
  --exclude-module streamlit --exclude-module matplotlib --exclude-module IPython \
  --noconfirm conversor_markdown.py
```
(`--collect-all youtube_transcript_api` é obrigatório porque o MarkItDown o importa de
forma lazy — sem isso o YouTube quebra no `.exe`.)

⚠️ **CRÍTICO p/ tamanho:** o Python global desta máquina tem `torch`/`torchvision`/
`transformers`/`bitsandbytes` instalados (de outros projetos). Hooks do PyInstaller os
arrastam para o `.exe` mesmo **sem nenhum dos nossos pacotes usá-los** (verificado:
markitdown/magika/rapidocr não importam torch/torchvision). Sozinho, `torch_cpu.dll` = **245 MB**.
Detalhe: excluir só `torch` NÃO basta — o `torchvision` (se não excluído) força o torch de
volta via hook. Precisa excluir `torch` **e** `torchvision`/`torchaudio` juntos.
Outros pesos-mortos do env global, também excluídos: `numba`/`llvmlite` (llvmlite.dll = 106 MB),
`ctranslate2` (60 MB), `pyarrow` (arrow.dll = 21 MB), `faster_whisper`. Nenhum é usado.
Progressão observada: sem excludes **616 MB** → −torch/transformers **470 MB** →
−torchvision **396 MB** → −numba/ctranslate2/pyarrow **~210 MB**.
Para baixar ainda mais (~150 MB): trocar `opencv-python` por `opencv-python-headless`
(remove ~57 MB de DLLs de vídeo/ffmpeg que o OCR não usa).
Saída em `dist/Conversor_Markdown.exe`. Build "cheio" (sem excludes) deu **616 MB**.
Os `--exclude-module` cortam só o que não usamos: **Azure/Document Intelligence** (OCR de
nuvem, pago, exige chave e manda doc pra nuvem — já temos OCR local), streamlit, matplotlib,
IPython. **YouTube e voz NÃO são excluídos** (decisão do usuário — voz fica para o Whisper).
`--noupx` evita compressão UPX (reduz falso-positivo de antivírus). Peso mínimo é limitado
pelo OCR (onnxruntime + opencv + modelos).

**Termo de aceite:** na 1ª execução o `AVISO_LEGAL` é exibido numa tela modal com
"Li e concordo"; o aceite fica salvo em `%LOCALAPPDATA%\ConversorMarkdown\config.json`
(`aviso_aceito == VERSAO`). Depois o texto fica no link "Aviso legal" do rodapé.
O nome do autor aparece só no rodapé (crédito), não no texto do aviso.

- `distribuicao/GUIA_INSTALACAO_COLEGAS.md` — guia leigo (inclui o passo do SmartScreen)
- `distribuicao/DOCUMENTO_PARA_TI_DPU.md` — doc técnico p/ liberar em máquina institucional

**Medo de vírus / SmartScreen:** o `.exe` não é assinado → aparece "O Windows protegeu
seu PC" (contornável via "Mais informações → Executar assim mesmo"). Solução definitiva:
assinatura digital (code signing), idealmente via certificado da DPU.

## Limitações conhecidas / próximos passos

- OCR de PDF escaneado depende da **qualidade da digitalização** (tortos/claros/manuscritos
  saem com erros). Engine atual: RapidOCR.
- Sem opção de **saída TXT** lado a lado com MD na mesma interface (só pela extensão no salvar).
- Sem **drag & drop** na lista.
- Só gera **arquivo único** unificado; não salva um `.md` por documento.
- Imagens/áudio com descrição via LLM (MarkItDown opcional) — **não usado** (exigiria chave OpenAI).

---

## Convenções

- Comentários e UI em **português (PT-BR)**.
- Não quebrar `pdf_para_txt.py` — é o backup de referência.
- MarkItDown sempre **offline** (`enable_plugins=False`, sem LLM/chave de API).
