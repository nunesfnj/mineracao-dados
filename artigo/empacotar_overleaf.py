"""Gera artigo/overleaf.zip: main.tex, referencias.bib, sbc-template.sty, sbc.bst e as figuras usadas no texto.

No zip, as figuras ficam na pasta figuras/ ao lado do main.tex, e o \\graphicspath
é ajustado para isso (no repositório, as figuras estão em ../figuras/).

Uso (a partir da raiz do repositório):
    python artigo/empacotar_overleaf.py
"""
import re
import zipfile
from pathlib import Path

ARTIGO = Path("artigo")
SAIDA = ARTIGO / "overleaf.zip"


def main():
    tex = (ARTIGO / "main.tex").read_text(encoding="utf-8")
    figuras = sorted(set(re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", tex)))
    tex_overleaf = tex.replace(r"\graphicspath{{../figuras/}}", r"\graphicspath{{figuras/}}")
    assert tex_overleaf != tex, "graphicspath não encontrado em main.tex"
    with zipfile.ZipFile(SAIDA, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("main.tex", tex_overleaf)
        z.write(ARTIGO / "referencias.bib", "referencias.bib")
        for t in ("sbc-template.sty", "sbc.bst"):
            z.write(ARTIGO / t, t)
        for f in figuras:
            z.write(Path("figuras") / f, f"figuras/{f}")
    print(f"gravado: {SAIDA} com {len(figuras)} figuras: {', '.join(figuras)}")


if __name__ == "__main__":
    main()
