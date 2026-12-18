r"""Tabla resumen del paper con los tres conjuntos de instancias practicas (tables/practical.tex): industriales de Elhedhli et al.
(2019) frente a LCGA, grandes de Feng et al. (2015) frente a HGA-L e industriales de Croci et al. (2026) frente a TBS.
Lee los resumenes que escriben los otros scripts:
  results/bpp/campaigns/v2/resumen_v2.json            (make_tables_v2.py)
  results/bpp/data_large/i5/data_large_s1_summary.json  (an_data_large.py)
  results/bpp/croci/i5/croci_e80lb_summary.json         (an_croci_e80.py, prefijo croci_e80lb)
uso: python make_practical_table.py"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
R = os.path.join(REPO, "results", "bpp")
ind = json.load(open(os.path.join(R, "campaigns", "v2", "resumen_v2.json")))
feng = json.load(open(os.path.join(R, "data_large", "i5", "data_large_s1_summary.json")))
croci = json.load(open(os.path.join(R, "croci", "i5", "croci_e80lb_summary.json")))

sc_lcga = ind["ind_table"]["time"][2] / ind["ind_table"]["time"][1]   # escala PassMark de LCGA a nuestra maquina


def f(x, d=1):
    return ("%%.%df" % d) % x


def row(name, inst, n, method, theirs, ours, t_theirs, t_ours, d=1, d_ours=1):
    diff = 100 * (ours - theirs) / theirs
    return "%s & %d & %s & %s & %s & \\textbf{%s} & $%s$\\%% & %s & %s\\\\" % (
        name, inst, n, method, f(theirs, d), f(ours, d_ours), f(diff), f(t_theirs, 0 if t_theirs >= 100 else 1), f(t_ours))


big, small = ind["ind"]["big"], ind["ind"]["small"]
rows = [
    row("\\citet{Elhedhli2019}, $n\\ge 500$", 80, "500--2000", "LCGA", big[1], big[0], big[4] * sc_lcga, big[3]),
    row("\\citet{Elhedhli2019}, $n<500$", 80, "50--200", "LCGA", small[1], small[0], small[4] * sc_lcga, small[3]),
    row("\\citet{Feng2015}", feng["instances"], "%d--%d" % (feng["n_min"], feng["n_max"]), "HGA-L", feng["hgal"], feng["ours"],
        feng["t_hgal_scaled"], feng["t_ours"], d_ours=0),   # una corrida por instancia
]
for key, label in (("restricted", "vertical axis"), ("all", "six orientations")):
    c = croci[key]
    # n de 2020 a 2941 cajas (Croci et al. 2026; sus instancias no estan en este repositorio)
    rows.append(row("\\citet{Croci2026}, %s" % label, c["instances"], "2020--2941", "TBS", c["tbs"] * c["instances"], c["pallets"],
                    c["t_tbs_scaled"], c["t_ours"], d=0, d_ours=0))

with open(os.path.join(REPO, "tables", "practical.tex"), "w") as fh:
    fh.write("% Generado por tools/analysis/make_practical_table.py; no editar a mano.\n"
             "\\begin{tabular}{@{}lrrlrrrrr@{}}\n\\toprule\n"
             " & & & & \\multicolumn{2}{c}{Bins} & & \\multicolumn{2}{c}{Time (s)}\\\\\n"
             "\\cmidrule(lr){5-6}\\cmidrule(lr){8-9}\n"
             "Instances & Inst. & $n$ & Method & Method & Ours (\\cfgB{}) & Diff. & Method & Ours\\\\\n\\midrule\n"
             + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")
print(open(os.path.join(REPO, "tables", "practical.tex")).read())
