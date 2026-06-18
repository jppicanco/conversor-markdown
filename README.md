# Conversor para Markdown

Ferramenta desktop (Windows) que converte documentos de vários formatos em um único
arquivo **Markdown**, otimizado para uso com IAs como o Claude. Funciona **100% offline** —
nenhum documento sai do computador.

Feito de forma voluntária e gratuita para auxiliar colegas Defensores e Defensoras Públicas.

## Recursos

- **Vários formatos:** PDF, Word (`.docx`), Excel (`.xlsx`), PowerPoint (`.pptx`), HTML,
  CSV, JSON, XML, EPub, ZIP
- **OCR automático** para PDFs escaneados (digitalizados) — offline, via RapidOCR
- **YouTube:** cole o link e extraia a legenda/transcrição do vídeo
- **Conversão em lote:** vários arquivos de uma vez, ou uma pasta inteira (com subpastas)
- Saída em um `.md` único, com separadores configuráveis
- Interface gráfica simples — sem terminal

## Como usar (usuário final)

Baixe o executável e dê dois cliques — não precisa instalar Python nem nada.
Veja o passo a passo em [`distribuicao/GUIA_INSTALACAO_COLEGAS.md`](distribuicao/GUIA_INSTALACAO_COLEGAS.md).

> Na primeira execução o Windows pode exibir "O Windows protegeu o seu PC" (SmartScreen),
> porque o programa não tem assinatura digital. Clique em **"Mais informações" → "Executar
> assim mesmo"**. Não é vírus — o código-fonte está aqui no repositório.

## Como rodar a partir do código

```bash
pip install pymupdf "markitdown[all]" rapidocr-onnxruntime
pip install -U youtube-transcript-api   # a versão do markitdown[all] vem desatualizada
python conversor_markdown.py
```

## Como gerar o executável (.exe)

Requer `pyinstaller`. O comando completo (com os cortes de peso) está documentado em
[`CLAUDE.md`](CLAUDE.md). O `.exe` resultante (~282 MB) embute tudo, inclusive o OCR.

## Tecnologias

- [PyMuPDF](https://pymupdf.readthedocs.io/) — extração de PDF
- [MarkItDown](https://github.com/microsoft/markitdown) (Microsoft) — demais formatos
- [RapidOCR](https://github.com/RapidAI/RapidOCR) — OCR offline (ONNX)

## Aviso legal

Versão **beta**, fornecida no estado em que se encontra, sem garantias. O uso é de
responsabilidade do usuário. O processamento é local; cabe ao usuário observar as normas
institucionais quanto ao tratamento de informações sigilosas. Texto completo dentro do
programa (rodapé → "Aviso legal").

## Licença

[MIT](LICENSE) — © 2026 João Paulo G. Picanço
