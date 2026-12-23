import json
import sys

import numpy as np

# Measurement bases of run 1, in job order. Leftmost letter = qubit 2.
BASES = ["XYY", "YXY", "YYX", "XXX", "XXZ", "XZX", "XZZ", "ZXX", "ZXZ", "ZZX", "ZZZ"]


def hamiltonian(mass_amu):
    """Symmetric (even) block of the 16-point double-well Hamiltonian, in cm^-1."""
    x = np.linspace(-0.70, 0.70, 16) * 1.8897261246
    h = x[1] - x[0]
    d = np.arange(16)[:, None] - np.arange(16)[None, :]
    kinetic = np.where(d == 0, np.pi**2 / 3, 2.0 * (-1.0)**d / np.where(d == 0, 1, d)**2)
    kinetic = kinetic / (2 * mass_amu * 1822.888486 * h**2)
    potential = 4.1 / 627.5094740631 * ((x / (0.35 * 1.8897261246))**2 - 1)**2
    even = np.zeros((16, 8))
    for j in range(8):
        even[j, j] = even[15 - j, j] = 1 / np.sqrt(2)
    return even.T @ (kinetic + np.diag(potential)) @ even * 219474.6313632


def projectors():
    had = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
    one = {"X": had, "Y": had @ np.diag([1, -1j]), "Z": np.eye(2)}
    out = []
    for b in BASES:
        u = np.kron(np.kron(one[b[0]], one[b[1]]), one[b[2]])
        out += [np.outer(row.conj(), row) for row in u]
    return np.array(out)


PROJ = projectors()
PF, PM = PROJ.transpose(0, 2, 1).reshape(-1, 64), PROJ.reshape(-1, 64)
H = {"H": hamiltonian(1.00782503), "D": hamiltonian(2.01410178)}


def max_likelihood(freq, steps):
    f, rho = freq.clip(0).ravel(), np.eye(8, dtype=complex) / 8
    for _ in range(steps):
        g = ((f / (PF @ rho.reshape(64)).real.clip(1e-12)) @ PM).reshape(8, 8)
        rho = g @ rho @ g
        rho /= np.trace(rho).real
    return rho


def analyse(prob, fold, steps=3000):
    readout = np.array([prob["cal", b, 0] for b in range(8)]).T
    inverse = np.linalg.inv(readout)
    result = {}
    for s in ("H", "D"):
        freq = np.array([inverse @ prob[fold, s, j] for j in range(len(BASES))])
        rho = max_likelihood(freq, steps)
        w, v = np.linalg.eigh(rho)
        top = v[:, -1]
        result[s] = (np.trace(rho @ H[s]).real, (top.conj() @ H[s] @ top).real, w[-1])
    return result


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "raw_counts_real.json"
    with open(path) as f:
        raw = json.load(f)
    prob, shots = {}, {}
    for key, counts in zip(raw["keys"], raw["counts"]):
        p = np.array([counts.get(format(b, "03b"), 0) for b in range(8)], float)
        shots[tuple(key)], prob[tuple(key)] = int(p.sum()), p / p.sum()

    exact = {s: np.linalg.eigvalsh(H[s])[0] for s in H}
    print(f"exact (cm^-1): H {exact['H']:.1f}  D {exact['D']:.1f}  diff {exact['H'] - exact['D']:.1f}")
    print("measured operators span", np.linalg.matrix_rank(PF), "of 64 dimensions")
    rng = np.random.default_rng(1)
    for fold in (1, 3):
        r = analyse(prob, fold)
        boot = []
        for _ in range(60):
            q = {k: rng.multinomial(shots[k], p) / shots[k] for k, p in prob.items()}
            b = analyse(q, fold, steps=1000)
            boot.append(b["H"][1] - b["D"][1])
        print(f"\ntwo-qubit gates x{fold}")
        for s in ("H", "D"):
            print(f"  {s}: full state {r[s][0]:7.1f}   main component {r[s][1]:6.1f}   weight {r[s][2]:.1%}")
        print(f"  main-component diff: {r['H'][1] - r['D'][1]:.1f} +/- {np.std(boot):.1f} (shot noise only)")


if __name__ == "__main__":
    main()
