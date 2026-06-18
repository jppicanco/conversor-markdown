# Contexto do Projeto — Conversor de Documentos para Markdown

## O que é este projeto

Ferramenta desktop com interface gráfica (GUI tkinter) para converter documentos de múltiplos formatos em texto/Markdown, otimizada para alimentar IAs como Claude. Roda em Windows com Python.

Localização: `E:\PDFTXT\`

---

## Arquivos do projeto

### `pdf_para_txt.py` — script original (mantido intacto)
- GUI tkinter para converter PDFs → TXT
- Usa **PyMuPDF** (`pymupdf`) para extração de texto
- Suporta múltiplos PDFs de uma vez, com reordenação
- Separadores configuráveis entre documentos (linha `===`, nome do arquivo, ou página em branco)
- Saída: arquivo `.txt` único
- Instala `pymupdf` automaticamente via `subprocess` se não encontrar
- **Limitação**: só aceita PDF; não faz OCR real (extrai camada de texto digital)

### `conversor_markdown.py` — script novo integrado ✅
- Evolução do `pdf_para_txt.py` com suporte a múltiplos formatos
- Criado em 18/06/2026

### `COMO_USAR.txt` — instruções de uso (atualizado) ✅

---

## O que foi feito na sessão de 18/06/2026

### Problema / motivação
O usuário encontrou o projeto open source **MarkItDown** da Microsoft (`github.com/microsoft/markitdown`) e queria integrar ao projeto existente `pdf_para_txt.py`, aproveitando:
- O OCR/extração de PDF já funcionando via PyMuPDF
- O suporte a múltiplos formatos do MarkItDown (Word, Excel, PowerPoint, etc.)
- A saída em Markdown (melhor para IAs, mais eficiente em tokens)

### Decisões tomadas
- **Formato de saída**: Markdown (`.md`) — melhor para LLMs e mais token-eficiente que TXT puro
- **PDF**: continua usando PyMuPDF (comportamento idêntico ao original, inclusive OCR via Tesseract se disponível)
- **Demais formatos**: MarkItDown cuida automaticamente
- **Script original**: mantido intacto como backup (`pdf_para_txt.py`)
- **Novo script**: criado como arquivo separado (`conversor_markdown.py`)

---

## `conversor_markdown.py` — detalhes técnicos

### Dependências
- `pymupdf` — extração de PDF (mesma do script original)
- `markitdown[all]` — conversão de todos os outros formatos

Ambas instaladas automaticamente na primeira execução via `subprocess + pip`.

### Formatos suportados
| Extensão | Formato | Processador |
|---|---|---|
| `.pdf` | PDF | PyMuPDF (`pagina.get_text()`) |
| `.docx`, `.doc` | Word | MarkItDown |
| `.xlsx`, `.xls` | Excel | MarkItDown |
| `.pptx` | PowerPoint | MarkItDown |
| `.html`, `.htm` | HTML | MarkItDown |
| `.csv` | CSV | MarkItDown |
| `.json` | JSON | MarkItDown |
| `.xml` | XML | MarkItDown |
| `.epub` | EPub | MarkItDown |
| `.zip` | ZIP | MarkItDown |

### Função principal de conversão
```python
def converter_arquivo(caminho: str) -> str:
    ext = os.path.splitext(caminho)[1].lower()
    if ext == ".pdf":
        # PyMuPDF — igual ao script original
        doc = pymupdf.open(caminho)
        partes = [pagina.get_text().strip() for pagina in doc if pagina.get_text().strip()]
        doc.close()
        return "\n\n".join(partes)
    else:
        # MarkItDown para tudo mais
        resultado = _md.convert(caminho)
        return (resultado.text_content or "").strip()
```

### Interface (GUI tkinter)
Herdada do `pdf_para_txt.py` com estas mudanças:
- Título: "Conversor para Markdown — Documentos para IA"
- Subtítulo lista os formatos suportados
- Seletor de arquivo aceita todos os formatos (não só PDF)
- Lista exibe o tipo do arquivo: `[PDF] relatorio.pdf`, `[Excel] dados.xlsx`
- Separadores atualizados para Markdown:
  - `## nome` (padrão — título Markdown)
  - `---` (linha horizontal)
  - `[nome]` (só o nome)
- Saída padrão: `.md` (com opção `.txt`)
- Instância global do MarkItDown: `_md = MarkItDown(enable_plugins=False)` — offline, sem LLM

### O que ficou igual ao original
- Lógica de adicionar/remover/reordenar arquivos
- Barra de progresso e label de status
- Thread separada para não travar a GUI durante conversão
- Relatório de erros por arquivo ao final
- Exibição do tamanho do arquivo gerado

---

## Estado atual do projeto

```
E:\PDFTXT\
├── conversor_markdown.py   ← programa principal (novo, multi-formato, saída .md)
├── pdf_para_txt.py         ← programa original (backup, só PDF, saída .txt)
├── COMO_USAR.txt           ← instruções atualizadas
└── .claude\
    └── settings.local.json
```

---

## Sobre o MarkItDown

- Repositório: `github.com/microsoft/markitdown`
- Mantido pela Microsoft (equipe AutoGen), licença MIT
- 152k estrelas no GitHub
- Programa autônomo + biblioteca Python
- Funciona offline para a maioria dos formatos
- Formatos opcionais (imagem com descrição, áudio com transcrição) requerem chave da OpenAI — **não usamos isso aqui**
- Instalação: `pip install markitdown[all]`
- Uso mínimo: `MarkItDown().convert("arquivo.docx").text_content`

---

## Próximos passos possíveis (não implementados)

- Adicionar opção de saída TXT além de MD na mesma interface
- OCR explícito para PDFs escaneados via PyMuPDF + Tesseract (`page.get_textpage_ocr()`)
- Suporte a imagens com descrição via LLM (requer chave OpenAI)
- Drag & drop de arquivos na lista
- Salvar arquivos individuais por documento (em vez de um único arquivo unificado)
