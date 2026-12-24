# Step B-Q: H/D zero-point energy on a real quantum computer

**Question.** Can a noisy quantum computer resolve the zero-point-energy (ZPE) difference between H and D in a small proton-transfer model?

**Answer so far.** Yes for this 3-qubit toy model, but only on the second attempt. My planned method failed in run 1. I diagnosed the saved data, fixed a new method and success criterion, and measured again.

| | ZPE(H) | ZPE(D) | H − D | Verdict |
|---|---|---|---|---|
| Exact (classical) | 752 | 578 | **174** | reference |
| Run 1, planned method: readout correction + ZNE | 1486 | 735 | 751 ± 38 | **fail** |
| Run 2, planned method: main component of the measured state | 757 | 584 | **173 ± 1** | **pass** |

All values are in cm⁻¹. The ± is shot noise only and does not include device errors. Success means H − D within 174 ± 50.

![Run 1 and run 2 on ibm_kingston](results/result_run2.png)

## What this does not show

- **No quantum advantage.** A laptop solves this problem exactly in under a second, and the circuit angles were optimised classically beforehand.
- **Not a prediction for a real molecule.** The barrier (4.1 kcal/mol) is close to the literature value for malonaldehyde, but the well positions (±0.35 Å) are assumed.
- **No proof of which fix worked.** Run 2 changed the qubits, the measurement bases, the error suppression and the analysis at the same time.
- **Not scalable as done.** Full state tomography needs 3ⁿ measurement bases for n qubits.
- **One successful run.** It has not been repeated.

## Model

A proton (or deuteron) moves in a symmetric double well:

V(x) = V_b [(x/x₀)² − 1]², with V_b = 4.1 kcal/mol (1434 cm⁻¹) and x₀ = 0.35 Å

The potential is identical for H and D. Only the mass changes, so any energy difference is an isotope effect.

| Exact, classical | ZPE | Tunnelling splitting |
|---|---|---|
| H | 752.2 | 95.9 |
| D | 578.1 | 15.4 |

Only the ZPE was measured on hardware. The tunnelling splittings are classical results.

## Method

1. Solve the model on a fine grid (401 points) as the reference.
2. Reduce it to 16 points (4 qubits). The error is 0.002 cm⁻¹.
3. Use left-right symmetry to reduce it to 3 qubits, with no further loss.
4. Optimise a circuit with 4 CX gates in a noiseless simulation. It reproduces both exact ZPEs.
5. Test error correction on three simulated IBM devices.
6. Run on `ibm_kingston` (IBM Quantum Open Plan).

## Run 1: the planned method failed

| Analysis | H | D | H − D |
|---|---|---|---|
| No correction | 1573 | 968 | 605 ± 23 |
| Readout correction | 1462 | 861 | 601 ± 23 |
| **Readout correction + ZNE (planned)** | 1486 | 735 | **751 ± 38** |

On the simulated devices the same method had an error of about 35 cm⁻¹. On hardware it was off by 577.

**Diagnosis from the saved counts** (`diagnose_run1.py`, no extra hardware time):

- The measured state was about 93% (H) and 95% (D) one main component. The rest was other states mixed in by noise.
- Those states have very high energies, so a few percent shifted the average by hundreds of cm⁻¹.
- ZNE assumes that amplifying two-qubit gate noise increases the error smoothly. For H it did not (1462 → about 1414), so the extrapolation did not help.
- The energy of the main component alone gave H − D = 172 ± 4.

I did **not** count that last number as a success, because I chose the method after seeing the data. It was a hypothesis for run 2.

## Run 2: method fixed before measuring

Fixed in `plan_run2.json` before the job was submitted:

- **Main method:** readout correction → tomography in all 27 Pauli bases → maximum-likelihood state → energy of the largest eigenvector
- **Success:** H − D within 174 ± 50 cm⁻¹, and the largest component above 50% for both H and D
- **Changes from run 1:** complete set of bases, no ZNE, XY4 dynamical decoupling, qubit 129 excluded

The plan was saved in a file but **was not published before the run**, so this is not a formal preregistration and the timing cannot be checked independently.

| Analysis | H | D | H − D |
|---|---|---|---|
| No correction | 1040 | 808 | 232 ± 19 |
| Readout correction | 926 | 691 | 235 ± 18 |
| **Main component (planned)** | 757 | 584 | **173 ± 1** |

The main component had a weight of 97.8% (H) and 97.9% (D). Each ZPE is still about 5 cm⁻¹ too high. These errors largely cancel in the difference, so ±1 understates the true uncertainty.

## Hardware record

| | Run 1 | Run 2 |
|---|---|---|
| Date | 2026-12-23 | 2026-12-23 |
| Device | `ibm_kingston` | `ibm_kingston` |
| Physical qubits (0, 1, 2) | 129, 118, 109 | 148, 149, 150 |
| Circuits × shots | 52 × 16384 | 62 × 8192 |
| Job ID | `dclhv4u3bgfs73drtbf0` | `dclip1kf4m3s73chp740` |

QPU time is stored as `usage_seconds` in the raw data files. Software: Qiskit 2.6.3, qiskit-ibm-runtime 0.53.0.

## Lessons learned

- **A good simulation is not a hardware result.** The noise models missed the error that mattered most.
- **Error correction can make things worse** when its assumption about the noise is wrong.
- **Save the raw counts.** The failure could be diagnosed without using more hardware time.
- **A method found after seeing the data needs new data** before it counts.

## Files

```
B_Q_quantum_ZPE/
├── README.md
├── diagnose_run1.py
├── notebooks/
│   ├── BQ_step1_2.ipynb
│   ├── BQ_step3_4_qubits_circuit.ipynb
│   ├── BQ_step5_noise.ipynb
│   ├── BQ_real_hardware.ipynb
│   └── BQ_real_hardware_run2.ipynb
├── Data/
│   ├── raw_counts_real.json
│   ├── raw_counts_run2.json
│   └── plan_run2.json
└── results/
    ├── result_real_hd.json
    ├── result_real_hd.png
    ├── raw_counts_run2.json
    └── result_run2.png
```

To reproduce the run-1 diagnosis (needs only numpy):

```
python diagnose_run1.py data/raw_counts_real.json
```

To rerun the hardware notebooks you need your own IBM Quantum API key. Type it into the prompt and never save it in a notebook.

## Run the notebooks
| Notebook | |
|---|---|
| Steps 1-2: double well | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/celes26protein-lab/qmmm-isotope-daily-learning/blob/main/B_Q_quantum_ZPE/notebooks/BQ_step1_2.ipynb) |
| Steps 3-4: qubits and circuit | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/celes26protein-lab/qmmm-isotope-daily-learning/blob/main/B_Q_quantum_ZPE/notebooks/BQ_step3_4_qubits_circuit.ipynb) |
| Step 5: noisy simulation | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/celes26protein-lab/qmmm-isotope-daily-learning/blob/main/B_Q_quantum_ZPE/notebooks/BQ_step5_noise.ipynb) |
| Run 1 on hardware | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/celes26protein-lab/qmmm-isotope-daily-learning/blob/main/B_Q_quantum_ZPE/notebooks/BQ_real_hardware.ipynb) |
| Run 2 on hardware | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/celes26protein-lab/qmmm-isotope-daily-learning/blob/main/B_Q_quantum_ZPE/notebooks/BQ_real_hardware_run2.ipynb) |

The hardware notebooks need your own IBM Quantum API key; the first three run as they are.

## Next steps

- Repeat run 2 unchanged to test reproducibility.
- Replace the model potential with an energy profile from step B (QM/MM).
- 
## Related work

- Proton dynamics in a double well on a two-qubit ion-trap device: [arXiv:2204.08571](https://arxiv.org/abs/2204.08571)
- Virtual distillation, which also targets the dominant eigenvector of a noisy state: [arXiv:2011.07064](https://arxiv.org/abs/2011.07064)

This project does not claim a new method. It applies known ideas to an H/D comparison and documents one failed and one successful run.
