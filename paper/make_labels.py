#!/usr/bin/env python3
r"""Genera los archivos de etiquetas que enlazan manuscrito y material suplementario.
  python3 make_labels.py main.aux supp supp_labels.tex         (etiquetas de main.aux, para \sref en main.tex)
  python3 make_labels.py supplement.aux main main_labels.tex   (etiquetas de supplement.aux, para \mref en supplement.tex)
El segundo argumento es el prefijo del nombre de la macro (supp@etiqueta o main@etiqueta).
Lee los \newlabel de un .aux y escribe un \def por etiqueta con el texto que imprimiria \ref."""
import re, sys

def group(s, i):
    """contenido del grupo {..} que empieza en s[i] (con llaves anidadas) y posicion siguiente"""
    d = 0
    for j in range(i, len(s)):
        d += (s[j] == "{") - (s[j] == "}")
        if d == 0:
            return s[i + 1:j], j + 1

def parse(aux):
    out = {}
    for line in open(aux, encoding="utf-8", errors="replace"):
        m = re.match(r"\\newlabel\{([^}]+)\}\{", line)
        if m:
            g, _ = group(line, m.end() - 1)           # {{num}{page}...}
            num, _ = group(g, 0)
            num = re.sub(r"\\relax|\\protect|\\hbox|\\[a-zA-Z]+\s?", "", num).strip()
            num = re.sub(r"\s+~", "~", num)                 # elsarticle escribe "Appendix ~A"
            out[m.group(1)] = num
    return out

def main(aux, prefix, dest):
    labs = parse(aux)
    with open(dest, "w", encoding="utf-8", newline="\n") as f:
        f.write("%% generado por make_labels.py a partir de %s; no editar a mano\n" % __import__("os").path.basename(aux))
        for k in sorted(labs):
            f.write("\\expandafter\\def\\csname %s@%s\\endcsname{%s}\n" % (prefix, k, labs[k]))
    print(dest, len(labs), "etiquetas")

if __name__ == "__main__":
    main(*sys.argv[1:4])
