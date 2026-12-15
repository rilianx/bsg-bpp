# Industrial instances (generator of Elhedhli, Gzara and Yildiz, 2019)

The 160 instances used in the paper for the industrial setting with vertical support. We generated them with the online
instance generator of S. Elhedhli, F. Gzara and B. Yildiz, "Three-dimensional bin packing and mixed-case palletization",
INFORMS Journal on Optimization 1(4) (2019) 323–352, doi:10.1287/ijoo.2019.0013, with the same characteristics as the
instances of that article: four classes (which differ in the distribution of the box volumes), n = 50, 100, 150, 200, 500,
1000, 1500 and 2000 boxes, five instances per cell.

File `cg_c<class>_<n>_<k>.txt`: first line `n L W H` (pallet of 1200 × 800 × 2055 mm), then one line `l w h` per box in mm.
The orientation of the boxes is fixed (no rotations). `tools/instances/convert_instance_cg.py` converts the output of the
generator to this format.

The volume bound of 151 of the 160 instances agrees with the lower bound that the article reports for the instance with the
same class, size and number (its Tables A.1–A.4, transcribed in `tools/analysis/literature/elhedhli_A.csv`);
`tools/analysis/check_instance_cg.py` makes a fuller comparison on the raw output of the generator.
