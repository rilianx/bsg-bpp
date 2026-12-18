# BSG_BPP: a single container loader with learned priorities for 3D bin packing

Code, instances and results of the paper

> I. Araya, N. Fuentes and G. Tello. *A single container loader with learned priorities for the three-dimensional bin packing problem.* Submitted to the European Journal of Operational Research.

Archived at Zenodo: https://doi.org/10.5281/zenodo.25250414

`BSG_BPP` solves the three-dimensional bin packing problem with identical bins. It loads the bins one at a time with BSG,
a beam search for the single container loading problem, guided by box profits that a squeaky wheel loop learns from one
construction to the next, and recombines the bins built during the search with a set covering or set partitioning model
(HiGHS). Vertical support, load bearing and a weight limit per bin are optional and are enforced inside the beam search.

## Build

Requirements: a C++11 compiler, CMake ≥ 3.5 and, for the recombination, [HiGHS](https://highs.dev) (MIT licence) installed so that CMake finds it
(`find_package(highs CONFIG)`). Without HiGHS, `BSG_BPP` builds without the recombination: the search runs, but `--milp` is not available.

```bash
mkdir build && cd build
cmake .. -DCMAKE_BUILD_TYPE=Release
make BSG_BPP
```

The experiments of the paper ran on Windows 11 with g++ (MSYS2/UCRT64) and HiGHS 1.15.1; the code also builds on Linux.

## Usage

```bash
build/BSG_BPP <instance file> [-i k] [options] [-o solution.csv]
```

An instance file has a first line `n L W H` (number of boxes and bin dimensions) and then one line `l w h` per box, or
`l w h weight maxload` with load bearing. The files of Martello, Pisinger and Vigo hold several instances; `-i k` selects
the k-th one (from 1). `build/BSG_BPP --help` lists all the options. The configurations of the paper (its Table C.4) are:

| Configuration | Options |
|---|---|
| A (benchmark of Martello et al.) | `--budget T --swo_lim --kappa 1.5547 -t 0.0033 VCS --min_fr 1.0 --max_bl 997 --harvest 8 --harvest_thr 0.8947` |
| B (industrial instances) | `--budget 30 --swo_lim --support area --partition --kappa 1 -t 2 VCS --min_fr 0.98 --max_bl 500` |
| B with load bearing | B with `--load_bearing --max_weight 2000` and `--rot_z` or `--rot` |
| Large instances (Feng et al.) | B with `--rot`, without `--support area --partition` |

where `VCS` stands for `--alpha 0.2884 --beta 3.4185 --gamma 0.8542 -p 0.0115`. Add `--rot` for the six orientations. Example:

```bash
build/BSG_BPP problems/clp/benchs/MPV/original/class1/50.txt -i 1 --budget 14 --swo_lim --kappa 1.5547 -t 0.0033 \
  --alpha 0.2884 --beta 3.4185 --gamma 0.8542 -p 0.0115 --min_fr 1.0 --max_bl 997 --harvest 8 --harvest_thr 0.8947 -o sol.csv
python3 problems/clp/validate_bpp.py problems/clp/benchs/MPV/original/class1/50.txt sol.csv -i 1
```

`problems/clp/validate_bpp.py` is an independent checker (it shares no code with the solver): every box exactly once, an allowed
orientation, inside the bin, no overlaps and, with `--support 0.7`, vertical support.

## Repository layout

| Path | Contents |
|---|---|
| `metasolver/`, `problems/clp/` | the solver (`main_bpp.cpp`; BSG in `metasolver/strategies`, blocks, spaces and the VCS function in `problems/clp`) |
| `problems/clp/benchs/MPV/original` | the 320 instances of Martello, Pisinger and Vigo (2000), classes 1 to 8 |
| `problems/clp/benchs/MPV/instances`, `instances23` | the generated development sets (240 instances of classes 1 and 4–8, 80 of classes 2 and 3) |
| `problems/clp/benchs/Elhedhli2019` | the 160 industrial instances, generated with the generator of Elhedhli, Gzara and Yildiz (2019) (see its README) |
| `problems/clp/benchs/Feng2015` | the 315 large instances of Feng, Moon and Shin (2015), converted to the format of the solver (see its README) |
| `problems/clp/benchs/MPV/gen_mpv.py`, `tools/instances/gen_mpv_sets.py` | the generator and the script that regenerates the blind set from its recorded seeds |
| `tools/instances/` | converters for the instances of Elhedhli et al. (2019), Feng et al. (2015) and Croci et al. (2026) |
| `tools/runners/run_campaign.py`, `tools/chains/` | the experiment runner (parallel runs, validation of every solution, one CSV per campaign) and the list of campaigns |
| `tools/irace/` | the irace scenarios of configurations A (`v2_mpv`) and B (`v2_ind`) |
| `tools/analysis/` | the scripts that build the tables and the figure of the paper; `literature/` holds the published values we compare with |
| `results/bpp/` | the result files of every experiment of the paper (see below) |
| `tables/` | the LaTeX tables as produced by the scripts; the paper inputs them directly |
| `paper/` | the manuscript (LaTeX sources, `main.pdf`, highlights and cover letter; see below) |

Comments in the source code and in the scripts are partly in Spanish.

## Results and reproduction of the tables

| Folder | Experiments |
|---|---|
| `results/bpp/campaigns/v2`, `results/bpp/campaigns/val1_*` | benchmark of Martello et al. (fixed orientation and rotations, budgets, ablation, blind set) and industrial instances with vertical support |
| `results/bpp/campaigns/v3` | single construction on the industrial instances, comparison of update rules, runs with one process at a time, diagnostics on classes 2 and 3 |
| `results/bpp/data_large/i5` | large instances of Feng et al. (2015) |
| `results/bpp/croci/i5` | industrial instances of Croci et al. (2026) with and without load bearing, with every solution (`*_sol`) |

Each CSV has one row per instance and configuration (bins, lower bound, time and the validation result). All runs were made on an
Intel Core i5-14400, four runs at a time with one thread each. The PowerShell scripts in those folders are the ones that ran the experiments
(with the paths of that machine). The main campaigns (`v2`, `v3`) ran with commit `f7a47b1b7` of the development repository
([NicoFuentese/Metasolver](https://github.com/NicoFuentese/Metasolver)), the large instances with `ff794959a` and the instances of Croci et al.
with `6d3fc0ba9`, which is the code of this repository; the later commits only add options (`--rot_z`, `--tau_frac`, `--load_bearing`, `--max_weight`).

```bash
python3 tools/analysis/make_tables_v2.py          # tables/v2_*.tex  (benchmark of Martello et al. and industrial instances)
python3 tools/analysis/an_v3.py                   # tables/v3_ind_comp.tex and the analyses of results/bpp/campaigns/v3
BPP_RESULTS=results/bpp/campaigns/v3 python3 tools/analysis/an_diag.py   # diagnostics on classes 2 and 3
python3 tools/analysis/an_data_large.py results/bpp/data_large/i5/data_large_s1.csv problems/clp/benchs/Feng2015
python3 tools/analysis/an_croci_e80.py results/bpp/croci/i5 <converted Croci instances> croci_e80lb
python3 tools/analysis/make_practical_table.py   # tables/practical.tex (summary of the three sets of practical instances)
python3 tools/analysis/plot_croci_pallets.py <croci repo>/instances/e80 <croci repo>/solutions/e80/k10 \
  results/bpp/croci/i5/croci_e80lb_rotz_s1_sol/e80_178455_B.csv 178455 croci_pallets
```

The analysis needs Python 3 with `numpy` and `scipy` (and `matplotlib` for the figure).

## Paper

`paper/main.tex` is the manuscript, in the `elsarticle` class of Elsevier; its tables are those of `tables/`. To build it:

```bash
cd paper && pdflatex main && bibtex main && pdflatex main && pdflatex main
```

`paper/submission/make_submission.py` flattens the sources into one file (Editorial Manager does not accept subfolders) and writes
the files for the journal to `paper/submission/out`.

## Instances that are not included

- **Croci et al. (2026)**: <https://github.com/Daddeee/tetris-beam-search-instances>, converted with `tools/instances/convert_croci_e80.py`
  (`--lb` adds the weight and the load capacity of every box).

## Licence

GNU General Public License v3.0 (see `LICENSE`).
