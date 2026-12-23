# Step A: N–H vs N–D in N-methylacetamide (NMA)

**Question.** If only the mass of one hydrogen is changed (H → D), which quantities
in a QM/MM calculation change and which do not?

**Short answer from this first pass.** Static quantities from a single point
(energy, Mulliken charges) are identical. A dynamical quantity (the N–H/N–D
stretching frequency in a short QM/MM MD) changes clearly. The mean bond length does
not change measurably. All dynamical results come from **one trajectory per isotope,
with one random seed**.

## System and method

- NMA (`ACE` + `NME`) in a TIP3P water box (`solvatebox ... 10.0`), ff14SB
- QM region: the whole NMA (`qmmask=':1-2'`, 12 atoms, 0 link atoms)
- QM method: PM3
- QM/MM coupling: electrostatic embedding with `qm_ewald=1, qm_pme=1`
- Water molecules are treated entirely with MM
- Starting structure: `min_qmmm.rst`, from a PM3 QM/MM minimisation of the
  tleap-generated structure

**H → D substitution.** Only the mass of atom 8 (the amide H on the NME residue)
was changed, from 1.008 to 2.014.

`Scripts/make_NMA_D.py` uses the ParmEd Python API and prints the mass before and
after the change.

> **Pitfall:** in the ParmEd command-line interpreter, `changeMass` is not a command. It
> printed `changeMass command not recognized`, still wrote `NMA_D.prmtop` and ended with
> `Done!`, but the file was unchanged (the H mass was still 1.0080 when re-read with
> `cpptraj atominfo`). **Always verify the mass after saving.**

## Experiment 1: single point, H vs D

Input: `Inputs/sp_pm3.in`. Same coordinates and settings; only the topology differs.

| | N–H | N–D |
|---|---|---|
| PM3 ESCF (printed, kcal/mol) | -49.8324 | -49.8324 |
| 12 Mulliken charges | reference | identical to 3 decimals |

Charges (QM and MM numbering are the same here): 1 H 0.091; 2 C -0.144; 3 H 0.058;
4 H 0.039; 5 C 0.250; 6 O -0.390; 7 N -0.062; 8 H 0.065; 9 C -0.076; 10 H 0.084;
11 H 0.017; 12 H 0.068 (sum 0.000).

This is expected: the electronic energy depends on nuclear *positions*, not masses.
"Identical" means identical to the printed digits; smaller differences were not checked.

## Experiment 2: short QM/MM MD, H vs D

Inputs: `Inputs/md_pm3_0.1ps.in` and `Inputs/md_pm3_0.5ps.in`

- PM3, time step 0.5 fs, constant volume
- 200 steps (0.1 ps) and 1000 steps (0.5 ps)
- Langevin thermostat, 300 K, `gamma_ln=2.0`
- No SHAKE: `ntc=1`, `ntf=1`, `qmshake=0`
- Random seed: `ig=12345`

| | 0.1 ps (200 frames) | 0.5 ps (1000 frames) |
|---|---|---|
| N–H peak (cm⁻¹) | 3336 | 3361 |
| N–D peak (cm⁻¹) | 2335 | 2477 |
| ratio H/D | 1.429 | 1.357 |
| raw frequency bin width (cm⁻¹) | ~330 | ~67 |
| mean N–H / N–D (Å) | not listed | 1.0010 / 1.0001 |
| std N–H / N–D (Å) | not listed | 0.0339 / 0.0250 |

The harmonic estimate for an isolated N–H / N–D oscillator from reduced masses is
about 1.37, and the 0.5 ps ratio (1.357) is close to it. **The comparison is weak:**
with a bin width of ~67 cm⁻¹, the ratio is uncertain by several percent, and the
0.1 ps ratio (1.429) shows how much the resolution matters.

The analysis script was checked on synthetic sine waves (input 3360 and 2450 cm⁻¹,
recovered 3360.6 and 2451.6).

## Interpretation

| | Effect of H → D |
|---|---|
| Electronic energy and charges at fixed geometry | unchanged |
| Stretching frequency | lower |
| Mean bond length | no measurable change |

An isotope substitution changes the nuclear motion through the mass, while the
electronic potential energy surface stays the same.

## What this shows and what it does not

**Shows (for this setup):**

- Energy and charges from a single point do not depend on the isotope
- The vibrational frequency of the substituted bond drops clearly with deuteration
- The mean bond length is practically unchanged

**Does not show:**

- Anything about kinetic isotope effects. Nuclei are classical here, so there is no
  zero-point energy and no tunnelling. Those must be added separately (see
  [step B-Q](../B_Q_quantum_ZPE/) for a small model)
- Whether PM3 frequencies agree with experiment or higher-level theory (not compared)
- Whether the difference in standard deviation (0.034 vs 0.025 Å) is real. In classical
  statistics at the same temperature, the distribution of positions does not depend on
  mass, so the two should agree in a long enough simulation. The difference is therefore
  more likely to come from the short sampling than from an isotope effect. This has not
  been tested
- Any effect of the box density. The MD started from a minimised structure at constant
  volume, without NPT equilibration

## Reproduce

```bash
conda activate amber_env
bash run_all.sh
```

`run_all.sh` collects the commands I ran by hand; **it has not been run end-to-end as
a single script**, so expect to fix small things. It covers experiment 1 and the 0.5 ps
run of experiment 2. `min_classical.in` and `md_classical.in` are kept from step 0 for
reference and are not needed for the QM/MM results.

## Next steps

- Replicates with different random seeds, for both N–H and N–D
- Longer trajectories, to improve the frequency resolution
