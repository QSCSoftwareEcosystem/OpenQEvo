# Summary of Krylov Subspace Methods for Many-Body Hamiltonians

**Krylov subspace methods** represent a powerful class of iterative linear algebra algorithms widely used in quantum simulation, electronic structure theory, and quantum many-body physics. Instead of manipulating the exponentially large Hamiltonian matrix $H$ directly, these methods project the dynamics or the eigenvalue problem onto a low-dimensional subspace constructed by repeatedly applying $H$ to an initial reference state $|\psi_0\rangle$. This approach underpins critical algorithms such as Lanczos exponentiation, the Davidson-Liu method, and modern quantum Krylov extensions (Motta et al., 2020; Stair et al., 2020).

---

## 1. Nature and Structure of the Hamiltonian
* **Exponential Dimensionality:** For a system of $N$ qubits or spin-orbitals, the Hamiltonian $H$ acts on a Hilbert space of dimension $2^N$. Krylov methods avoid explicit matrix storage by relying exclusively on matrix-vector multiplications, $H|\phi\rangle$, which can be computed efficiently if $H$ is sparse or expressed as a sum of Pauli strings (Stair et al., 2020).
* **Subspace Generation:** The $m$-dimensional Krylov subspace $\mathcal{K}_m(H, |\psi_0\rangle)$ is defined as:
$$\mathcal{K}_m(H, |\psi_0\rangle) = \text{span}\big\{ |\psi_0\rangle, H|\psi_0\rangle, H^2|\psi_0\rangle, \dots, H^{m-1}|\psi_0\rangle \big\}$$
* **Orthogonalization Dynamics:** On classical computers, the Lanczos process uses a three-term recurrence relation to construct an orthonormal basis $\{|v_0\rangle, |v_1\rangle, \dots, |v_{m-1}\rangle\}$ for this subspace, tridiagonalizing the Hamiltonian operator into a small $m \times m$ matrix $T_m$ (Takahashi & del Campo, 2025).
* **Quantum Extensions:** In quantum computing, real-time or imaginary-time evolved states $e^{-iHt_j}|\psi_0\rangle$ are often used to generate non-orthogonal quantum Krylov subspaces, circumventing the need to physically implement high powers of $H$ on noisy hardware (Stair et al., 2020; Cortes & Gray, 2022).

---

## 2. Computational Scaling
### Overview
The primary efficiency of Krylov subspace methods stems from the fact that the subspace dimension $m$ required to find the ground state energy or simulate real-time evolution to a high precision is typically *orders of magnitude smaller* than the total dimension of the Hilbert space ($m \ll 2^N$). However, computational complexity varies significantly between classical implementations and quantum-classical hybrids.

### Complexity Analysis

#### I. Error and Convergence Scaling
* **Ground State Convergence:** For qDRIFT-based real-time Krylov diagonalization, the bound on the ground state energy error contains a term that decays exponentially with the Krylov dimension $d$, $8\left(1 + \frac{\pi\Delta'}{4\|H\|}\right)^{-2d+1}$, where $\Delta'$ is a rescaled version of the gap $\Delta = E_1 - E_0$ between the ground state and the first excited state (Piccinelli et al., 2026, Eq. 10).
* **Time Evolution Precision:** For the unitary evolution $e^{-iHt}|\psi_0\rangle$, the weight of the evolved state outside the first $n+1$ Krylov vectors obeys a propagation limit: for time-independent Lanczos coefficients $b_n$ and $n \gg 1$, $\Theta_n(t) \le \exp[-(n+1)\ln((n+1)/vt)]$, with speed $v = (b_1 b_2 \cdots b_{n+1})^{1/(n+1)}$. Once the Krylov dimension comfortably exceeds $vt$, this leakage is super-exponentially small (Takahashi & del Campo, 2025). This is a propagation limit, not an explicit error bound for a truncated Lanczos propagator.

#### II. Memory, Gate Count, and Measurement Costs
* **Classical Bottleneck:** Classically, storing the Lanczos vectors requires memory proportional to the Hilbert space size ($O(2^N)$) (Motta et al., 2020). Furthermore, global re-orthogonalization is often required to combat numerical precision loss, introducing an $O(m^2 2^N)$ computational overhead.
* **Quantum Circuit Depth:** For quantum Krylov methods, implementing the basis states requires executing time-evolution unitaries $e^{-iHt_j}$. These are compiled with Trotter or qDRIFT circuits and are proposed as a lower-cost alternative to standard Quantum Phase Estimation (QPE) (Stair et al., 2020; Cortes & Gray, 2022), although even a single first-order Trotter step can be too deep for chemistry Hamiltonians on current hardware (Piccinelli et al., 2026).
* **Measurement Scaling:** The main bottleneck for quantum Krylov methods is the severe measurement cost. To set up the generalized eigenvalue problem $H C = E S C$, one must measure the overlap matrix elements $S_{jk} = \langle \psi_0 | e^{iHt_j} e^{-iHt_k} | \psi_0 \rangle$ and Hamiltonian elements $H_{jk}$ (Stair et al., 2020). For Hamiltonian-based generalized eigenvalue problems this requires $O(L m^2)$ calls to the quantum computer, with $L$ the number of Hamiltonian terms, which can scale poorly if $m$ must be large (Cortes & Gray, 2022).

#### III. Complexity Summary Table

| Metric | Classical Lanczos Method | Quantum Krylov Subspace |
| :--- | :--- | :--- |
| **Memory / Qubit Cost** | Exponential Space ($O(2^N)$ floating points) | Linear Qubit Space ($O(N)$ physical qubits) |
| **Primary Computational Cost** | $m$ Matrix-Vector Products ($O(m \cdot \text{nnz}(H))$) | $O(L m^2)$ Calls to the Quantum Computer |
| **Ancilla Qubits Required** | N/A | 0 to 1 (depending on Hadamard test usage) |
| **Hardware Suitability** | Restricted to small systems | High for NISQ / Early Fault-Tolerant devices |

---

## 3. Advantages of Krylov Subspace Methods
* **Extreme Space Efficiency on Quantum Hardware:** Quantum Krylov methods do not require the multi-ancilla registers of phase estimation: QLanczos runs without ancillae (Motta et al., 2020), and Hadamard-test estimation of off-diagonal elements uses a single ancilla, which symmetry-based multi-fidelity estimation can avoid (Cortes & Gray, 2022).
* **Rapid Ground and Excited State Extraction:** Unlike variational approaches (VQE), whose extensions to excited states grapple with optimization challenges, solving the small projected matrix equation yields both ground and low-lying excited states simultaneously (Motta et al., 2020; Cortes & Gray, 2022; Tkachenko et al., 2024).
* **No Variational Optimization Landscapes:** Because the final step solves a deterministic generalized eigenvalue problem classically, these methods completely bypass the barren plateaus, local minima, and erratic optimization landscapes that plague VQE algorithms (Motta et al., 2020; Cortes & Gray, 2022).

---

## 4. Disadvantages of Krylov Subspace Methods
* **The "Ill-Conditioned Matrix" Wall:** As the size of the non-orthogonal quantum Krylov subspace $m$ increases, the basis states can become nearly linearly dependent. This causes the overlap matrix $S$ to become highly ill-conditioned (singular values close to zero), making the classical generalized eigenvalue problem highly sensitive to sampling noise (Stair et al., 2020; Cortes & Gray, 2022).
* **Dependence on Initial State Quality:** If the reference state $|\psi_0\rangle$ has a vanishingly small overlap with the true target state $|\Psi_{\text{exact}}\rangle$, the Krylov subspace will converge slowly, requiring a large $m$ to resolve the correct energy states; convergence depends on the overlap of the guess vector with the true solution (Cortes & Gray, 2022; Piccinelli et al., 2026).

---

## 5. Algorithmic Accelerations and Hybrid Variants
* **Regularized Singular Value Decomposition (SVD):** To counter the ill-conditioned behavior of the overlap matrix $S$, modern algorithms employ truncated SVD or thresholding schemes. This zeroes near-zero singular values of $S$ when its inverse is constructed, or applies a regularization threshold, before solving the generalized eigenvalue problem (Cortes & Gray, 2022; Piccinelli et al., 2026).
* **Randomized & Sample-Based Krylov:** Recent developments combine sample-based Krylov quantum diagonalization (SKQD) with qDRIFT randomized compilation of the propagator (SqDRIFT), shortening the time-evolution circuits from which samples are collected while retaining SKQD's convergence guarantees (Piccinelli et al., 2026).

---

## References
* **Cortes, C. L., & Gray, S. K.** (2022). Quantum Krylov subspace algorithms for ground- and excited-state energy estimation. *Physical Review A*, *105*(2), 022417. https://doi.org/10.1103/PhysRevA.105.022417 (arXiv:2109.06868)
* **Motta, M., Sun, C., Tan, A. T. K., O’Rourke, M. J., Ye, E., Minnich, A. J., Brandão, F. G. S. L., & Chan, G. K.-L.** (2020). Determining eigenstates and thermal states on a quantum computer using quantum imaginary time evolution. *Nature Physics*, *16*(2), 205–210. https://doi.org/10.1038/s41567-019-0704-4
* **Piccinelli, S., Baiardi, A., Barison, S., Rossmannek, M., Carrera Vazquez, A., Tacchino, F., Mensa, S., Altamura, E., Alavi, A., Motta, M., Robledo-Moreno, J., Kirby, W., Sharma, K., Mezzacapo, A., & Tavernelli, I.** (2026). *Quantum chemistry with provable convergence via randomized sample-based Krylov quantum diagonalization*. arXiv preprint arXiv:2508.02578 (v2, January 2026).
* **Stair, N. H., Huang, R., & Evangelista, F. A.** (2020). A multireference quantum Krylov algorithm for strongly correlated electrons. *Journal of Chemical Theory and Computation*, *16*(4), 2236–2245. https://doi.org/10.1021/acs.jctc.9b01125
* **Takahashi, K., & del Campo, A.** (2025). Krylov subspace methods for quantum dynamics with time-dependent generators. *Physical Review Letters*, *134*, 030401. https://doi.org/10.1103/PhysRevLett.134.030401 (arXiv:2408.08383)
* **Tkachenko, N. V., Cincio, L., Boldyrev, A. I., Tretiak, S., Dub, P. A., & Zhang, Y.** (2024). Quantum Davidson algorithm for excited states. *Quantum Science and Technology*, *9*, 035012. https://doi.org/10.1088/2058-9565/ad3a97
