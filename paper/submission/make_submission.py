#!/usr/bin/env python3
r"""Arma los archivos para subir el paper a la revista (Editorial Manager no acepta subcarpetas).
Expert Systems with Applications usa revision doble ciega, asi que el manuscrito, el suplemento y las fuentes
que se suben son la version anonima (\anontrue: sin autores, agradecimientos ni enlaces al repositorio):
  out/manuscript_anonymous.pdf, out/supplementary_anonymous.pdf   manuscrito y material suplementario anonimos
  out/source/, out/main_source.zip   main.tex anonimo aplanado, references.bib, main.bbl, la figura y highlights.txt
  out/title_page.pdf   autores, afiliaciones, correos, ORCID, agradecimientos y enlaces (title_page.tex, authors.tex)
  out/declaration_of_interest.pdf, out/orcid.pdf, out/cover_letter.pdf, out/highlights.txt
  out/main.pdf, out/supplementary.pdf   version con autores (preprint)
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


def build(top, workdir, anon=False):
    """aplana top (main.tex o supplement.tex) en workdir, lo compila y devuelve (pdf, problemas en el log)"""
    os.makedirs(workdir, exist_ok=True)
    stem = os.path.splitext(top)[0]
    tex = expand(os.path.join(PAPER, top)).replace("{figures/croci_pallets}", "{croci_pallets}")
    if anon:
        assert tex.count("\\anonfalse\n") == 1
        tex = tex.replace("\\anonfalse\n", "\\anontrue\n")
        # quita del texto (no solo del PDF) lo que identifica a los autores: bloques \ifanon\else...\fi
        # y, en los condicionales en linea \ifanon A\else B\fi, deja solo A
        tex = re.sub(r"\\ifanon\\else\n.*?\n\\fi\n?", "", tex, flags=re.S)
        tex = re.sub(r"(?<!newif)\\ifanon (.*?)\\else.*?\\fi", lambda m: m.group(1), tex, flags=re.S)
        assert "\\ifanon\\else" not in tex and "\\ifanon " not in tex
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
    shutil.copy(main_pdf, os.path.join(OUT, "main.pdf"))
    full_bad = main_bad
    # version anonima: la que se sube
    shutil.rmtree(SUPP, ignore_errors=True)
    supp_pdf, supp_bad = build("supplement.tex", SUPP, anon=True)
    shutil.copy(supp_pdf, os.path.join(OUT, "supplementary_anonymous.pdf"))
    shutil.rmtree(SUPP, ignore_errors=True)
    shutil.rmtree(SRC, ignore_errors=True)
    main_pdf, bad = build("main.tex", SRC, anon=True)
    shutil.copy(main_pdf, os.path.join(OUT, "manuscript_anonymous.pdf"))
    keep = ["main.tex", "references.bib", "main.bbl", "croci_pallets.pdf", "highlights.txt"]
    for f in os.listdir(SRC):
        if f not in keep:
            os.remove(os.path.join(SRC, f))
    with zipfile.ZipFile(os.path.join(OUT, "main_source.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for f in keep:
            z.write(os.path.join(SRC, f), f)
    for doc in ["cover_letter", "title_page", "declaration_of_interest", "orcid"]:
        run(["pdflatex", "-interaction=nonstopmode", "-output-directory", OUT, doc + ".tex"], HERE)
        for f in os.listdir(OUT):
            if f.startswith(doc + ".") and not f.endswith(".pdf"):
                os.remove(os.path.join(OUT, f))
    shutil.copy(os.path.join(PAPER, "highlights.txt"), OUT)
    print("main con autores: %d problemas en el log" % full_bad)
    print("main aplanado: %d problemas en el log (undefined o errores)" % bad)
    print("suplemento: %d problemas en el log" % supp_bad)
    print("listo:", sorted(os.listdir(OUT)), sorted(os.listdir(SRC)))


if __name__ == "__main__":
    main()
