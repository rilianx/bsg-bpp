#!/usr/bin/env python3
r"""Arma los archivos para subir el paper a la revista (Editorial Manager no acepta subcarpetas):
  out/source/  main.tex aplanado (todos los \input expandidos), references.bib, main.bbl, la figura y highlights.txt
  out/main_source.zip  lo mismo en un zip
  out/main.pdf, out/cover_letter.pdf
  out/supplementary.pdf  material suplementario (anexos A a C; supplement.tex), que se sube aparte
main.tex y supplement.tex se citan entre si con supp_labels.tex y main_labels.tex (los genera make_labels.py).
Compila el main aplanado para comprobar que da el mismo PDF.
uso: python3 make_submission.py   (desde paper/submission)"""
import os, re, shutil, subprocess, sys, zipfile
HERE = os.path.dirname(os.path.abspath(__file__))
PAPER = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
SRC = os.path.join(OUT, "source")


def expand(path):
    txt = open(path, encoding="utf-8").read()
    out = []
    for line in txt.split("\n"):
        code = re.split(r"(?<!\\)%", line, maxsplit=1)[0]
        m = re.search(r"\\input\{([^}]+)\}", code)
        if m:
            f = m.group(1)
            f = f if f.endswith(".tex") else f + ".tex"
            inner = expand(os.path.join(PAPER, f)).rstrip("\n")
            line = code[:m.start()] + inner + code[m.end():]
        out.append(line)
    return "\n".join(out)


def run(cmd, cwd):
    subprocess.run(cmd, cwd=cwd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def build(top, workdir, bib=True):
    """aplana top (main.tex o supplement.tex) en workdir, lo compila y devuelve (pdf, problemas en el log)"""
    os.makedirs(workdir, exist_ok=True)
    stem = os.path.splitext(top)[0]
    tex = expand(os.path.join(PAPER, top)).replace("{figures/croci_pallets}", "{croci_pallets}")
    assert "\\input{" not in tex
    open(os.path.join(workdir, stem + ".tex"), "w", encoding="utf-8").write(tex)
    for f in ["references.bib", "highlights.txt", "figures/croci_pallets.pdf"]:
        shutil.copy(os.path.join(PAPER, f), workdir)
    run(["pdflatex", "-interaction=nonstopmode", stem], workdir)
    run(["bibtex", stem], workdir)
    run(["pdflatex", "-interaction=nonstopmode", stem], workdir)
    run(["pdflatex", "-interaction=nonstopmode", stem], workdir)
    log = open(os.path.join(workdir, stem + ".log"), encoding="latin-1").read()
    return os.path.join(workdir, stem + ".pdf"), len(re.findall(r"undefined|^!", log, re.M))


def labels(workdir, aux_stem, prefix, dest):
    """actualiza el archivo de etiquetas; devuelve True si cambio"""
    path = os.path.join(PAPER, dest)
    old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
    subprocess.run([sys.executable, os.path.join(PAPER, "make_labels.py"),
                    os.path.join(workdir, aux_stem + ".aux"), prefix, path], stdout=subprocess.DEVNULL)
    return old != open(path, encoding="utf-8").read()


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(SRC)
    SUPP = os.path.join(OUT, "supp_build")
    for f in ["supp_labels.tex", "main_labels.tex"]:       # etiquetas de arranque si no existen
        if not os.path.exists(os.path.join(PAPER, f)):
            open(os.path.join(PAPER, f), "w").write("")
    for _ in range(3):                                    # manuscrito y suplemento se citan entre si
        shutil.rmtree(SUPP, ignore_errors=True)
        supp_pdf, supp_bad = build("supplement.tex", SUPP)
        changed = labels(SUPP, "supplement", "supp", "supp_labels.tex")
        shutil.rmtree(SRC, ignore_errors=True)
        main_pdf, main_bad = build("main.tex", SRC)
        changed = labels(SRC, "main", "main", "main_labels.tex") or changed
        if not changed:
            break
    shutil.copy(supp_pdf, os.path.join(OUT, "supplementary.pdf"))
    shutil.rmtree(SUPP, ignore_errors=True)
    bad = main_bad
    shutil.copy(os.path.join(SRC, "main.pdf"), os.path.join(OUT, "main.pdf"))
    keep = ["main.tex", "references.bib", "main.bbl", "croci_pallets.pdf", "highlights.txt"]
    for f in os.listdir(SRC):
        if f not in keep:
            os.remove(os.path.join(SRC, f))
    with zipfile.ZipFile(os.path.join(OUT, "main_source.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for f in keep:
            z.write(os.path.join(SRC, f), f)
    run(["pdflatex", "-interaction=nonstopmode", "-output-directory", OUT, "cover_letter.tex"], HERE)
    for f in os.listdir(OUT):
        if f.startswith("cover_letter.") and not f.endswith(".pdf"):
            os.remove(os.path.join(OUT, f))
    print("main aplanado: %d problemas en el log (undefined o errores)" % bad)
    print("suplemento: %d problemas en el log" % supp_bad)
    print("listo:", sorted(os.listdir(OUT)), sorted(os.listdir(SRC)))


if __name__ == "__main__":
    main()
