# Conversor para Markdown — Informações técnicas para a TI

Documento para a equipe de TI avaliar a liberação do programa em máquinas institucionais.

---

## O que é

Aplicativo desktop (Windows) que converte documentos de vários formatos em um arquivo
de texto Markdown (`.md`), para uso com assistentes de IA. Desenvolvido internamente
por um Defensor para uso da equipe.

- **Interface:** janela gráfica (sem linha de comando), feita em Python/tkinter.
- **Distribuição:** executável único (`Conversor_Markdown.exe`) gerado com PyInstaller.

---

## Garantia de sigilo — processamento 100% local

**Nenhum documento é enviado para a internet.** Todo o processamento (extração de texto,
OCR, conversão) ocorre na própria máquina, offline. O programa **não faz requisições de rede**:

- Extração de PDF: biblioteca **PyMuPDF** (local).
- Conversão de Office/HTML/etc.: **MarkItDown** da Microsoft, configurado **sem plugins
  e sem LLM** (`enable_plugins=False`) — não usa serviços de nuvem nem chaves de API.
- OCR de PDFs escaneados: **RapidOCR** (modelos ONNX locais) — roda offline.

Isso é compatível com o tratamento de documentos sigilosos.

---

## Por que pode disparar SmartScreen / antivírus

O executável **não possui assinatura digital de código** (code signing). Por isso:

- O **Windows SmartScreen** exibe "O Windows protegeu o seu PC" na primeira execução.
- Alguns **antivírus** podem gerar falso-positivo — comportamento conhecido de
  binários empacotados com PyInstaller (o empacotador, não o conteúdo, é o que dispara
  a heurística).

### Como liberar (opções para a TI)

1. **Assinatura digital (solução definitiva):** se a DPU possuir um certificado de
   *code signing* (ex.: emitido por AC do ICP-Brasil ou certificado corporativo),
   assinar o `.exe` elimina o aviso do SmartScreen e reduz falso-positivos.
   Ferramenta: `signtool.exe` (Windows SDK).
2. **Allowlist / exceção:** adicionar o hash do executável à lista de permitidos do
   antivírus corporativo e/ou política do SmartScreen via GPO.
3. **Verificação independente:** o hash SHA-256 do arquivo pode ser conferido no
   VirusTotal antes da liberação.

---

## Tecnologias / dependências embutidas

| Componente | Função | Licença |
|---|---|---|
| Python 3.13 | Runtime | PSF |
| PyMuPDF | Extração de PDF | AGPL/comercial |
| MarkItDown (Microsoft) | Conversão multi-formato | MIT |
| RapidOCR (ONNX) | OCR offline | Apache-2.0 |
| tkinter | Interface gráfica | PSF |

Todas as bibliotecas são open source e o processamento é local.

---

## Requisitos de máquina

- Windows 10/11 64-bit.
- ~1 GB de espaço em disco (o executável é grande por embutir os modelos de OCR).
- Sem necessidade de instalar Python ou qualquer dependência — tudo vem no `.exe`.
- Sem necessidade de privilégios de administrador para executar (não instala nada no
  sistema; roda como aplicativo portátil).

---

## Contato

Programa mantido internamente. Código-fonte (Python) disponível para auditoria mediante
solicitação ao Defensor responsável.
