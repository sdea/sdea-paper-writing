# Notes: S3DXRD annealing experiment on Ni/YSZ electrode (target: Acta Materialia)

## Sample and experiment
- Ni-8YSZ hydrogen electrode (~15 um) on 8YSZ electrolyte (~10 um), from Ni-3YSZ anode-supported half cell. NiO-YSZ reduced 1 h at 850 C.
- FIB lift-out pillar. Measured sub-volume: 4 x 14 x 14 um3, voxel 100 nm.
- Scanning 3D X-ray diffraction (S3DXRD) at ESRF ID11, 42 keV, beam focused to 100 nm, 100 nm steps, 5 ms exposure. XRF maps used to register the two volumes.
- State 1: as reduced. Then annealed ex situ 800 C, 24 h, 5% H2 / 95% Ar, cooled within 1 h. State 2: same volume measured again.
- Grain segmentation threshold 3 deg misorientation, grains < 5 voxels removed. ImageD11 + DREAM.3D.

## Results so far
- Ni grains: 807 in state 1 -> 489 in state 2.
- Grain tracking: 443 grains of state 2 (91%) traced back to state 1. 364 grains of state 1 not found in state 2 (disappeared).
- Ni grain size distribution lognormal in both states. Mean grain size 0.42 um -> 0.56 um.
- Grains larger than average in state 1 tend to grow (Fig. grainsize, panel C: volume change vs D_initial/<D_initial>).
- No significant texture in either state (MRD close to 1). No orientation relationship between Ni and YSZ.
- Ni is highly twinned: Sigma3 and Sigma9 boundaries dominate; their fraction increases from state 1 to state 2. (exact fractions: still need to pull from the analysis)
- Phase boundary areas: Ni-pore and Ni-YSZ areas decrease after annealing, YSZ-pore nearly unchanged. (numbers are in Table 1 of the analysis notebook, not copied here yet)
- Disappearing grains: the smallest in the distribution, higher boundary curvature, often next to pores. Largest reduction in local curvature is at the Ni-pore interface.
- No correlation between grain boundary misorientation and whether a grain disappears.
- Lattice strain in state 1: tensile on Ni side, compressive on YSZ side of Ni/YSZ boundaries.

## Figures planned
- fig:maps: 2D slices and 3D volumes of Ni and YSZ grains, state 1 (IPF-Z colors)
- fig:grains: Ni grains state 1 vs state 2, twin boundaries in yellow, regions R1/R2 where grains disappear
- fig:grainsize: A) size distributions, B) IPF, C) volume change vs relative size, D) misorientation distribution
- tab:grains: grain and grain-boundary counts, both states
