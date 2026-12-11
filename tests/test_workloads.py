"""Tests for controlled and domain-motivated publication workloads."""

import math

import numpy as np
import pytest

import openqevo
from openqevo.workloads import (
    commutator_graph_density,
    controlled_pauli_hamiltonian,
    h2_two_qubit,
    heisenberg_chain,
    pauli_words_commute,
    transverse_field_ising,
)


def test_pauli_commutation_uses_parity():
    assert pauli_words_commute("XX", "YY")
    assert not pauli_words_commute("XI", "ZI")
    with pytest.raises(ValueError, match="same length"):
        pauli_words_commute("X", "XX")


@pytest.mark.parametrize("structure", ["commuting", "mixed", "dense"])
def test_controlled_workloads_are_reproducible_and_normalized(structure):
    kwargs = {
        "n_qubits": 3,
        "term_count": 3,
        "lambda_norm": 2.5,
        "pauli_weight": 1,
        "commutator_structure": structure,
        "coefficient_distribution": "skewed",
        "seed": 17,
    }
    first = controlled_pauli_hamiltonian(**kwargs)
    second = controlled_pauli_hamiltonian(**kwargs)

    assert first.to_dict() == second.to_dict()
    assert math.isclose(first.lambda_norm, 2.5)
    assert all(term.weight == 1 for term in first.terms)
    assert first.mapping_metadata["commutator_graph_density"] == pytest.approx(
        commutator_graph_density(first)
    )
    if structure == "commuting":
        assert commutator_graph_density(first) == 0


def test_spin_models_have_expected_terms_and_are_hermitian():
    tfim = transverse_field_ising(3)
    heisenberg = heisenberg_chain(3)

    assert len(tfim.terms) == 5
    assert len(heisenberg.terms) == 9
    assert np.allclose(tfim.to_matrix(), tfim.to_matrix().conj().T)
    assert np.allclose(heisenberg.to_matrix(), heisenberg.to_matrix().conj().T)


def test_h2_archived_operator_has_transparent_provenance():
    hamiltonian = h2_two_qubit()

    assert hamiltonian.units == "hartree"
    assert len(hamiltonian.terms) == 5
    assert hamiltonian.mapping_metadata["molecule"] == "H2"
    assert "does not claim" in hamiltonian.mapping_metadata["scope_note"]


def test_trotter_error_bound_matches_two_term_formulas():
    hamiltonian = openqevo.PauliHamiltonian(
        identifier="xz",
        terms=(openqevo.PauliTerm(1.0, "X"), openqevo.PauliTerm(1.0, "Z")),
    )
    # (t^2/2)||[Z,X]|| = 1 and (t^3/12)||[Z,[Z,X]]|| + (t^3/24)||[X,[X,Z]]|| = 1/2.
    assert openqevo.trotter_error_bound(hamiltonian, 1.0, steps=1, order=1) == 1.0
    assert openqevo.trotter_error_bound(hamiltonian, 1.0, steps=1, order=2) == 0.5


@pytest.mark.parametrize(("order", "method"), [(1, "trotter_s1"), (2, "trotter_s2")])
def test_estimated_steps_meet_the_error_target(order, method):
    hamiltonian = openqevo.heisenberg_chain(4)
    exact = openqevo.get("exact").evolve(hamiltonian, t=1.0)
    steps = openqevo.estimate_trotter_steps(hamiltonian, 1.0, epsilon=1e-2, order=order)
    error = np.linalg.norm(
        openqevo.get(method).evolve(hamiltonian, t=1.0, steps=steps) - exact, ord=2
    )

    assert error <= 1e-2
    bound = openqevo.trotter_error_bound
    assert bound(hamiltonian, 1.0, steps=steps, order=order) <= 1e-2
    assert bound(hamiltonian, 1.0, steps=steps - 1, order=order) > 1e-2


def test_trotter_error_bound_rejects_unsupported_order():
    with pytest.raises(ValueError, match="order 1, 2, or 4"):
        openqevo.estimate_trotter_steps(
            openqevo.h2_two_qubit(), 1.0, epsilon=1e-3, order=8
        )


def _grouped_ising(n_qubits):
    # Couplings first, field second: two consecutive, internally commuting groups.
    terms = openqevo.transverse_field_ising(n_qubits).terms
    return openqevo.PauliHamiltonian(
        identifier="grouped-ising",
        terms=tuple(sorted(terms, key=lambda term: "X" in term.pauli_word)),
    )


def test_fourth_order_bound_holds_and_meets_target():
    hamiltonian = _grouped_ising(5)
    exact = openqevo.get("exact").evolve(hamiltonian, t=1.0)
    for steps in (1, 4, 16):
        error = np.linalg.norm(
            openqevo.get("trotter_s4").evolve(hamiltonian, t=1.0, steps=steps) - exact,
            ord=2,
        )
        bound = openqevo.trotter_error_bound(hamiltonian, 1.0, steps=steps, order=4)
        assert error <= bound

    steps = openqevo.estimate_trotter_steps(hamiltonian, 1.0, epsilon=1e-4, order=4)
    error = np.linalg.norm(
        openqevo.get("trotter_s4").evolve(hamiltonian, t=1.0, steps=steps) - exact,
        ord=2,
    )
    assert error <= 1e-4


def test_fourth_order_bound_needs_two_commuting_groups():
    with pytest.raises(ValueError, match="internally commuting groups"):
        openqevo.trotter_error_bound(
            openqevo.heisenberg_chain(3), 1.0, steps=1, order=4
        )
