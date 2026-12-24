# QM/MM Learning Log: Hydrogen Isotope Effects

![Reproduce](https://github.com/celes26protein-lab/qmmm-isotope-daily-learning/actions/workflows/reproduce.yml/badge.svg?branch=main)

A learning log of hydrogen/deuterium isotope effects, from QM/MM simulations with
AmberTools (`sander`) to a small experiment on a real quantum computer.

> **Status (December 2026):** Step A: first full pass done, replicates not yet run.
> Step B-Q: two hardware runs done. Steps B, C and D are planned.
> This is a learning project, not a validated protocol.

## Roadmap

Each step has its own folder and README once it has started.

| Step | System | Question | Status |
|---|---|---|---|
| [A](A_NMA_ND/) | N-methylacetamide (NMA) in water, N–H vs N–D | What does a mass change do in QM/MM? Which quantities change, which do not? | first pass done |
| B | Small proton-transfer model (QM/MM) | Reaction coordinate; zero-point-energy correction for H vs D | planned |
| [B-Q](B_Q_quantum_ZPE/) | 1D model of proton transfer on a quantum computer, H vs D | Can a noisy quantum computer resolve the H/D zero-point-energy difference? | run 1 failed, run 2 passed |
| C | Small H-abstraction model (O–H, as in antioxidant chemistry) | Radicals / open-shell QM; barrier trends | planned |
| D | Hydrogen isotopes in a carbon nanotube | Quantum sieving; likely needs path-integral methods rather than plain QM/MM | planned |

<img width="100%" src="https://raw.githubusercontent.com/celes26protein-lab/qmmm-isotope-daily-learning/main/tunnelling_H_vs_D.svg" alt="Proton and deuteron tunnelling in a model double well"/>

## Results so far

- **A: mass changes the motion, not the electronic energy.** In a single-point PM3 QM/MM
  calculation, the energy and charges were identical for N–H and N–D. In a 0.5 ps
  trajectory, the stretching peak moved from 3361 to 2477 cm⁻¹. This is one trajectory
  with one random seed.
- **B-Q: the planned method failed first, then a new one passed.** The exact H/D
  zero-point-energy difference of the model is 174 cm⁻¹. On `ibm_kingston`, run 1 gave
  751 ± 38. After a diagnosis of the saved data, I fixed a new method before run 2,
  which gave 173 ± 1 (shot noise only). This is a 3-qubit toy model that a laptop solves
  exactly, so it shows no quantum advantage.

## Environment

**QM/MM (steps 0–4 and A)**

- macOS, conda environment `amber_env`
- AmberTools 24.8 (conda-forge build `cuda_None_nompi`: CPU only, no pmemd)
- `tleap`, `sander` (QM/MM), `cpptraj`, ParmEd
- Force field: ff14SB; water model: TIP3P; solvation: `solvatebox ... 10.0` (Å)
- QM methods tried: PM3, AM1, PM6, DFTB3 (semi-empirical / tight-binding)

**Quantum computing (step B-Q)**

- Google Colab, Qiskit 2.6.3, qiskit-ibm-runtime 0.53.0
- IBM Quantum Open Plan (free), device `ibm_kingston`

## Foundations (done before step A)

Steps 0–4 used N-methylacetamide (NMA = `ACE`+`NME`) and the alanine dipeptide
(`ACE ALA NME`) in water. The main lesson: Mulliken charges depend strongly on the QM
method and on where the QM/MM boundary is cut.

<details>
<summary>Show steps 0–4 and selected numbers</summary>

The NMA-in-water setup was based on the system used in Ross Walker's AMBER tutorial,
A Simple Coupled Potential QM/MM Simulation. The input settings in this repository are
my own and are not intended to reproduce the tutorial exactly.

| Step | System / QM region | Calculation | What was learned |
|---|---|---|---|
| 0 | NMA in water, MM only | minimisation + 1 ps MD | tleap → sander workflow |
| 1 | NMA, QM = whole NMA (`:1-2`), PM3 | minimisation + 0.1 ps QM/MM MD | reading `&qmmm`; 12 QM atoms, 0 link atoms |
| 2 | Alanine dipeptide, QM = ALA only (`:2`), PM3 | minimisation only | cutting covalent bonds at the boundary gives link atoms (`nlink = 2`, H caps, 1.09 Å) |
| 3 | Same dipeptide and structure | single points with PM3, AM1, PM6, DFTB3 | Mulliken charges depend strongly on the QM method |
| 4 | Same structure, PM6 | single points, QM region = ALA / ACE+ALA / whole dipeptide | charges near the boundary depend strongly on where the boundary is cut |

Mulliken charges for the alanine dipeptide (converged NPT structure):

| Atom (ALA) | PM3 | AM1 | PM6 | DFTB3 |
|---|---|---|---|---|
| N | -0.157 | -0.510 | -0.652 | -0.609 |
| carbonyl C | 0.320 | 0.202 | 0.338 | 0.386 |
| carbonyl O | -0.377 | -0.333 | -0.508 | -0.438 |

| QM region (PM6) | QM atoms | link atoms | N | carbonyl C | carbonyl O |
|---|---|---|---|---|---|
| ALA only | 10 | 2 | -0.652 | 0.338 | -0.508 |
| ACE+ALA | 16 | 1 | -0.391 | 0.395 | -0.455 |
| whole dipeptide | 22 | 0 | -0.384 | 0.548 | -0.644 |

These calculations used a single structure and one calculation per condition. They show
how large the differences can be, but they are not benchmarks. No experimental data or
higher-level electronic-structure calculations were used to determine which charge
distribution is "correct".

</details>

## Lessons learned (mistakes included)

1. **"Finished" is not "converged".** `FINAL RESULTS` is printed even when the
   maximum number of minimisation cycles is reached. Always check `RMS`/`GMAX`.
   My first method comparison used unconverged structures (RMS ≈ 13) and had to be redone.
2. **Minimisation with SHAKE stalled** at the same RMS (≈ 13) after 314 steps and
   did not improve even after 2000+ steps; I did not find the cause. Minimising without
   SHAKE converged (RMS ≈ 0.09), followed by a short SHAKE-on relaxation MD.
3. **NPT needed more time than expected.** After the first 20 ps the density was
   still only ≈ 0.69–0.75 g/cm³ and rising (negative pressure, box shrinking);
   after ~70 ps in total it settled at ≈ 0.98 g/cm³.
4. **Two atom numberings exist in the output**: `QM_NO` (inside the QM region)
   and `MM_NO` (whole system). Do not mix them.
5. **Tools can fail silently.** ParmEd's command line printed "command not
   recognized", still wrote the output file and ended with "Done!"; the file was unchanged.
   Always re-read the result (see step A).
6. **A good simulation is not a hardware result.** In step B-Q, the error correction
   worked on simulated devices and failed on the real one.
7. **A method found after seeing the data needs new data.** In step B-Q, I fixed the new
   method and the success criterion before measuring again.

## Scope and limitations

These are learning experiments on specific setups, not systematic benchmarks.

- **Steps 0–4 and A:** no replicates, no convergence study with respect to simulation
  length, no systematic QM-method benchmark, no comparison with experiment, and no
  higher-level QM reference
- **Step B-Q:** a toy model with assumed well positions, and one successful run that has
  not been repeated

The numbers are observations, not general conclusions about the accuracy of QM/MM or
quantum computers.

## Future direction

The longer-term goal is to understand where conventional QM/MM is useful for isotope
effects and where it becomes insufficient:

classical MD → QM/MM → zero-point effects → proton transfer → isotope-dependent dynamics → nuclear quantum effects

Next steps:

- Step A: replicates with different random seeds
- Step B: a QM/MM energy profile for proton transfer, which can then replace the model
  potential in step B-Q
- Step D: quantum sieving, which may need methods that treat nuclear quantum effects
  explicitly instead of only changing hydrogen masses

## Acknowledgement

Step B-Q was developed with the help of an AI assistant (Claude). Details are in its README.

## License

MIT
