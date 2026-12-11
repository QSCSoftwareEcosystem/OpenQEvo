"""Tests for Trotter-Suzuki decompositions via the registry."""

import numpy as np
import pytest

import openqevo

# Pauli matrices
SIGMA_X = np.array([[0, 1], [1, 0]], dtype=complex)
SIGMA_Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
SIGMA_Z = np.array([[1, 0], [0, -1]], dtype=complex)


class TestRegistry:
    def test_methods_registered(self):
        methods = openqevo.list_methods()
        assert "trotter_s1" in methods
        assert "trotter_s2" in methods
        assert "exact" in methods

    def test_list_methods_detail(self):
        details = openqevo.list_methods_detail()
        names = [d["name"] for d in details]
        assert "trotter_s1" in names
        sources = {d["name"]: d["source"] for d in details}
        assert sources["trotter_s1"] == "algorithms-thrust"
        assert sources["exact"] == "openqevo"

    def test_unknown_method_raises(self):
        with pytest.raises(KeyError, match="Unknown method"):
            openqevo.get("nonexistent")


class TestFirstOrder:
    def setup_method(self):
        self.method = openqevo.get("trotter_s1")

    def test_single_term_is_exact(self):
        terms = [SIGMA_Z]
        exact = openqevo.get("exact").evolve(terms, t=1.0)
        approx = self.method.evolve(terms, t=1.0, steps=1)
        np.testing.assert_allclose(approx, exact, atol=1e-12)

    def test_converges_with_more_steps(self):
        terms = [SIGMA_X, SIGMA_Z]
        exact = openqevo.get("exact").evolve(terms, t=1.0)

        error_10 = np.linalg.norm(self.method.evolve(terms, t=1.0, steps=10) - exact)
        error_100 = np.linalg.norm(self.method.evolve(terms, t=1.0, steps=100) - exact)
        assert error_100 < error_10

    def test_result_is_unitary(self):
        terms = [SIGMA_X, SIGMA_Y, SIGMA_Z]
        result = self.method.evolve(terms, t=0.5, steps=10)
        identity = result @ result.conj().T
        np.testing.assert_allclose(identity, np.eye(2), atol=1e-12)

    def test_empty_terms_raises(self):
        with pytest.raises(ValueError, match="At least one"):
            self.method.evolve([], t=1.0, steps=1)

    def test_missing_steps_raises(self):
        with pytest.raises(TypeError, match="steps"):
            self.method.evolve([SIGMA_Z], t=1.0)

    def test_zero_steps_raises(self):
        with pytest.raises(ValueError, match="at least 1"):
            self.method.evolve([SIGMA_Z], t=1.0, steps=0)


class TestSecondOrder:
    def setup_method(self):
        self.method = openqevo.get("trotter_s2")

    def test_single_term_is_exact(self):
        terms = [SIGMA_Z]
        exact = openqevo.get("exact").evolve(terms, t=1.0)
        approx = self.method.evolve(terms, t=1.0, steps=1)
        np.testing.assert_allclose(approx, exact, atol=1e-12)

    def test_more_accurate_than_first_order(self):
        terms = [SIGMA_X, SIGMA_Z]
        exact = openqevo.get("exact").evolve(terms, t=1.0)
        steps = 10

        s1 = openqevo.get("trotter_s1")
        error_s1 = np.linalg.norm(s1.evolve(terms, t=1.0, steps=steps) - exact)
        error_s2 = np.linalg.norm(self.method.evolve(terms, t=1.0, steps=steps) - exact)
        assert error_s2 < error_s1

    def test_result_is_unitary(self):
        terms = [SIGMA_X, SIGMA_Y, SIGMA_Z]
        result = self.method.evolve(terms, t=0.5, steps=10)
        identity = result @ result.conj().T
        np.testing.assert_allclose(identity, np.eye(2), atol=1e-12)


class TestExactEvolution:
    def setup_method(self):
        self.method = openqevo.get("exact")

    def test_known_result(self):
        t = np.pi / 4
        result = self.method.evolve([SIGMA_Z], t)
        expected = np.array([[np.exp(-1j * t), 0], [0, np.exp(1j * t)]], dtype=complex)
        np.testing.assert_allclose(result, expected, atol=1e-12)

    def test_identity_at_zero_time(self):
        result = self.method.evolve([SIGMA_X, SIGMA_Z], t=0.0)
        np.testing.assert_allclose(result, np.eye(2), atol=1e-12)


def test_trotter_formulas_are_exact_for_commuting_terms():
    hamiltonian = openqevo.PauliHamiltonian(
        identifier="commuting-zi-iz",
        terms=(
            openqevo.PauliTerm(0.7, "ZI"),
            openqevo.PauliTerm(-0.2, "IZ"),
        ),
    )
    exact = openqevo.get("exact").evolve(hamiltonian, t=1.3)

    for method_name in ("trotter_s1", "trotter_s2", "trotter_s4"):
        approximation = openqevo.get(method_name).evolve(hamiltonian, t=1.3, steps=3)
        np.testing.assert_allclose(approximation, exact, atol=1e-12)


def test_trotter_convergence_slopes_match_expected_orders():
    hamiltonian = openqevo.PauliHamiltonian(
        identifier="noncommuting-xz",
        terms=(
            openqevo.PauliTerm(1.0, "X"),
            openqevo.PauliTerm(1.0, "Z"),
        ),
    )
    exact = openqevo.get("exact").evolve(hamiltonian, t=1.0)
    steps = np.array([8, 16, 32, 64, 128])

    slopes = {}
    for method_name in ("trotter_s1", "trotter_s2", "trotter_s4"):
        errors = np.array(
            [
                np.linalg.norm(
                    openqevo.get(method_name).evolve(
                        hamiltonian, t=1.0, steps=int(count)
                    )
                    - exact,
                    ord=2,
                )
                for count in steps
            ]
        )
        slopes[method_name] = np.polyfit(np.log(steps), np.log(errors), 1)[0]

    assert -1.1 < slopes["trotter_s1"] < -0.9
    assert -2.1 < slopes["trotter_s2"] < -1.9
    assert -4.1 < slopes["trotter_s4"] < -3.9


def test_eighth_order_composition_converges_at_order_eight():
    cycles = openqevo.operations.MALEZIC_OSTMEYER8_Q30_CYCLES
    assert len(cycles) == 30
    assert abs(sum(f + r for f, r in cycles) - 1.0) < 1e-14

    weights = openqevo.operations.MALEZIC_OSTMEYER8_STAGES
    assert len(weights) == 21
    assert weights == tuple(reversed(weights))
    assert abs(sum(weights) - 1.0) < 1e-15

    hamiltonian = openqevo.heisenberg_chain(3)
    exact = openqevo.get("exact").evolve(hamiltonian, t=1.0)
    steps = np.array([1, 2, 4])
    for name in ("trotter_s8", "trotter_s8_q30"):
        errors = [
            np.linalg.norm(
                openqevo.get(name).evolve(hamiltonian, t=1.0, steps=int(r)) - exact,
                ord=2,
            )
            for r in steps
        ]
        slope = np.polyfit(np.log(steps), np.log(errors), 1)[0]
        assert -8.5 < slope < -7.5, name


@pytest.mark.parametrize(
    ("method_name", "stages"),
    [("trotter_s4", 5), ("trotter_s8", 21), ("trotter_s8_q30", 30)],
)
def test_composition_operation_output_matches_dense_path(method_name, stages):
    hamiltonian = openqevo.heisenberg_chain(3)
    method = openqevo.get(method_name)
    dense = method.run(hamiltonian, t=0.6, steps=2)
    operations = method.run(hamiltonian, t=0.6, steps=2, representation="operations")
    terms = len(hamiltonian.terms)

    np.testing.assert_allclose(
        operations.output.to_unitary(), dense.unitary, atol=1e-12
    )
    sweeps = 2 * stages * 2
    assert operations.costs.formula_level_pauli_operations == sweeps * terms
    assert operations.costs.adjacent_merged_pauli_operations == sweeps * (terms - 1) + 1


def _perturbed_ising(alpha):
    base = openqevo.transverse_field_ising(5)
    return openqevo.PauliHamiltonian(
        identifier=f"perturbed-ising-{alpha}",
        terms=tuple(
            openqevo.PauliTerm(
                term.coefficient * (alpha if "X" in term.pauli_word else 1.0),
                term.pauli_word,
            )
            for term in base.terms
        ),
    )


def test_symplectic_corrector_removes_alpha_linear_error():
    # Default reference group: the diagonal ZZ couplings; perturbation: the X field.
    errors = {}
    for alpha in (0.1, 0.01):
        hamiltonian = _perturbed_ising(alpha)
        exact = openqevo.get("exact").evolve(hamiltonian, t=2.0)
        errors[alpha] = [
            np.linalg.norm(
                openqevo.get(name).evolve(hamiltonian, t=2.0, steps=20) - exact, ord=2
            )
            for name in ("trotter_s2", "trotter_s2_corrected")
        ]
    plain, corrected = errors[0.01]
    assert corrected < plain / 20
    # Plain error is linear in alpha, corrected error close to quadratic.
    assert errors[0.1][1] / corrected > 50


def test_corrected_operations_match_exact_corrector_formula():
    from scipy.linalg import expm

    hamiltonian = _perturbed_ising(0.1)
    reference = [
        i for i, term in enumerate(hamiltonian.terms) if "X" not in term.pauli_word
    ]
    a = sum(hamiltonian.terms[i].to_matrix() for i in reference)
    v = hamiltonian.to_matrix() - a
    dt = 2.0 / 10
    step = expm(-1j * a * dt / 2) @ expm(-1j * v * dt) @ expm(-1j * a * dt / 2)
    c = dt**2 / 24 * (a @ v - v @ a)
    expected = expm(c) @ np.linalg.matrix_power(step, 10) @ expm(-c)

    method = openqevo.get("trotter_s2_corrected")
    result = method.run(hamiltonian, t=2.0, steps=10, representation="operations")
    np.testing.assert_allclose(result.output.to_unitary(), expected, atol=1e-6)
    assert result.parameters["reference_term_indices"] == reference
    circuit = method.run(hamiltonian, t=2.0, steps=10, representation="circuit")
    assert circuit.costs.circuit_depth > 0


def test_corrected_formula_rejects_invalid_partitions():
    method = openqevo.get("trotter_s2_corrected")
    hamiltonian = openqevo.heisenberg_chain(3)
    with pytest.raises(ValueError, match="commute internally"):
        method.run(hamiltonian, t=1.0, steps=2, reference_term_indices=[0, 1])
    with pytest.raises(ValueError, match="must not be empty"):
        method.run(
            hamiltonian,
            t=1.0,
            steps=2,
            reference_term_indices=list(range(len(hamiltonian.terms))),
        )
    with pytest.raises(TypeError, match="PauliHamiltonian"):
        method.evolve([SIGMA_X, SIGMA_Z], t=1.0, steps=2)


def test_fourth_order_corrector_matches_exact_formula_and_gains():
    from scipy.linalg import expm

    from openqevo.operations import CPF4_CORRECTOR_CONSTANT, SUZUKI4_STAGES

    hamiltonian = _perturbed_ising(0.01)
    reference = [
        i for i, term in enumerate(hamiltonian.terms) if "X" not in term.pauli_word
    ]
    a = sum(hamiltonian.terms[i].to_matrix() for i in reference)
    v = hamiltonian.to_matrix() - a
    dt = 2.0 / 10

    def s2(h):
        return expm(-1j * a * h / 2) @ expm(-1j * v * h) @ expm(-1j * a * h / 2)

    step = np.eye(a.shape[0], dtype=complex)
    for weight in SUZUKI4_STAGES:
        step = s2(weight * dt) @ step
    nested = a @ v - v @ a
    for _ in range(2):
        nested = a @ nested - nested @ a
    c = CPF4_CORRECTOR_CONSTANT * dt**4 * nested
    expected = expm(c) @ np.linalg.matrix_power(step, 10) @ expm(-c)

    corrected = openqevo.get("trotter_s4_corrected").evolve(
        hamiltonian, t=2.0, steps=10
    )
    np.testing.assert_allclose(corrected, expected, atol=1e-9)
    exact = openqevo.get("exact").evolve(hamiltonian, t=2.0)
    plain = openqevo.get("trotter_s4").evolve(hamiltonian, t=2.0, steps=10)
    assert np.linalg.norm(corrected - exact, 2) < np.linalg.norm(plain - exact, 2) / 20
