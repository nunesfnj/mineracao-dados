# Artigo (formato SBC)

Arquivos:

- `main.tex`: texto do artigo, em português, com resumo e abstract.
- `referencias.bib`: referências (todas conferidas em registros bibliográficos).
- Figuras: lidas de `../figuras/` (geradas por `src/estrutura_rede.py` e `src/analise_sobrevivencia.py`).

## O que o grupo precisa fornecer

1. **Template oficial da SBC.** Copie para esta pasta `sbc-template.sty` e `sbc.bst`
   (do modelo de artigos do site da SBC, ou do modelo "SBC Paper" do Overleaf).
   Eles não foram incluídos porque não foi possível baixar os arquivos oficiais
   de forma verificável.
2. **Autores.** Preencha os `\todo{...}` de `main.tex`: departamento e e-mails.
3. **Link do repositório.** Troque `<URL-DO-REPOSITORIO>` quando a decisão de
   torná-lo público (ou não) estiver tomada. Hoje ele é privado.

## Compilar

```powershell
cd artigo
latexmk -pdf main.tex
```

O artigo deve ficar entre 8 e 14 páginas. Procure por `TODO` no PDF antes de entregar.

## Números

Todos os números do texto vêm de `data/analysis/` (`estrutura_rede.md`,
`resultados.md`, `recortes.md`, `validacao.md`). Se refizer as análises, confira o texto.
