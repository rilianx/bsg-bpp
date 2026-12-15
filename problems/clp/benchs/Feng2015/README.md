# Large instances of Feng, Moon and Shin (2015)

The 315 instances (21 sizes, n = 100, 250, ..., 5000, 15 instances each) of X. Feng, I. Moon and J. Shin,
"Hybrid genetic algorithms for the three-dimensional multiple container packing problem",
Flexible Services and Manufacturing Journal 27 (2015) 451–477, doi:10.1007/s10696-013-9181-8.

The authors published them at http://scm.snu.ac.kr/research/Data_Large.rar, an address that is no longer active. We took the
copy kept in https://github.com/gtello79/MCLP_BinPackingProblem (`benchs/Data_Large`, commit 938b251), the repository of an earlier
stage of this project, and converted it with `tools/instances/convert_data_large.py`: first line `n L W H` (container of
20 × 8 × 8 ft, 6096 × 2438 × 2438 mm), then one line `l w h` per box in mm (the original files give the boxes in cm).
The article allows the six orientations and has no support requirement.

The copy agrees with the published results: in 19 of the 21 sizes, the mean wasted volume reported for HGA-L plus the mean
volume of the boxes gives a whole number of containers over the 15 instances (`tools/analysis/an_data_large.py` prints the check).
