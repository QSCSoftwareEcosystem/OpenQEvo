"""Trotter-Suzuki product formulas for computing ``exp(-i H t)``.

The formulas are executable reference implementations with analytic controls,
operation-sequence output, and deterministic logical compilation.  Formal
Algorithms Thrust sign-off is tracked separately from software verification.
"""

from __future__ import annotations

import operator
from typing import Any

import numpy as np
from numpy.typing import NDArray
from scipy.linalg import expm

from openqevo.base import EvolutionMethod
from openqevo.hamiltonian import (
    HamiltonianInput,
    PauliHamiltonian,
    dense_terms,
    hamiltonian_provenance,
    term_labels,
)
from openqevo.methods.advanced import _reference_indices
from openqevo.operations import (
    MALEZIC_OSTMEYER8_Q30_CYCLES,
    composition_cycles,
    corrected_trotter_operation_sequence,
    trotter_operation_sequence,
)
from openqevo.registry import register
from openqevo.result import (
    EvolutionCosts,
    EvolutionResult,
    implementation_provenance,
    runtime_environment,
)


@register("trotter_s1")
class TrotterFirstOrder(EvolutionMethod):
    """First-order Trotter-Suzuki decomposition."""

    description = "First-order product formula: [prod_k exp(-i H_k dt)]^n"
    source = "algorithms-thrust"

    def evolve(
        self,
        terms: HamiltonianInput,
        t: float,
        **params: Any,
    ) -> NDArray[np.complexfloating]:
        """Approximate exp(-i H t) using first-order Trotter.

        Parameters
        ----------
        terms : list of ndarray
            Hermitian matrices H_k where H = sum(terms).
        t : float
            Total evolution time.
        **params
            steps : int
                Number of Trotter steps (required).
        """
        steps = _step_count(params)
        matrix_terms = dense_terms(terms)

        dt = t / steps
        dim = matrix_terms[0].shape[0]
        result = np.eye(dim, dtype=complex)

        step_unitary = np.eye(dim, dtype=complex)
        for h_k in matrix_terms:
            step_unitary = expm(-1j * h_k * dt) @ step_unitary

        for _ in range(steps):
            result = step_unitary @ result

        return result

    def run(
        self,
        terms: HamiltonianInput,
        t: float,
        **params: Any,
    ) -> EvolutionResult:
        representation = _result_representation(params)
        steps = _step_count(params)
        labels = term_labels(terms)
        operations = steps * len(labels)
        costs = EvolutionCosts(
            formula_level_pauli_operations=operations,
            adjacent_merged_pauli_operations=operations,
        )
        if isinstance(terms, PauliHamiltonian):
            raw_sequence = trotter_operation_sequence(terms, t, steps=steps, order=1)
            sequence = raw_sequence.compact_adjacent()
            circuit = sequence.compile_reference()
            costs = EvolutionCosts(
                formula_level_pauli_operations=len(raw_sequence.operations),
                adjacent_merged_pauli_operations=len(sequence.operations),
                compiled_one_qubit_gates=circuit.one_qubit_gates,
                compiled_two_qubit_gates=circuit.two_qubit_gates,
                circuit_depth=circuit.depth,
            )
            output = _select_output(
                representation=representation,
                unitary_factory=lambda: self.evolve(terms, t, steps=steps),
                sequence=sequence,
                circuit=circuit,
            )
        else:
            _require_dense_unitary_output(representation)
            output = self.evolve(terms, t, steps=steps)
        return _trotter_result(
            method=self,
            terms=terms,
            t=t,
            steps=steps,
            labels=labels,
            output=output,
            representation=representation,
            costs=costs,
        )


@register("trotter_s2")
class TrotterSecondOrder(EvolutionMethod):
    """Second-order (symmetric) Trotter-Suzuki decomposition."""

    description = (
        "Symmetric product formula: "
        "[prod_k exp(-i H_k dt/2) * prod_k(rev) exp(-i H_k dt/2)]^n"
    )
    source = "algorithms-thrust"

    def evolve(
        self,
        terms: HamiltonianInput,
        t: float,
        **params: Any,
    ) -> NDArray[np.complexfloating]:
        """Approximate exp(-i H t) using second-order Trotter.

        Parameters
        ----------
        terms : list of ndarray
            Hermitian matrices H_k where H = sum(terms).
        t : float
            Total evolution time.
        **params
            steps : int
                Number of Trotter steps (required).
        """
        steps = _step_count(params)
        matrix_terms = dense_terms(terms)

        dt = t / steps
        dim = matrix_terms[0].shape[0]
        result = np.eye(dim, dtype=complex)

        forward = np.eye(dim, dtype=complex)
        for h_k in matrix_terms:
            forward = expm(-1j * h_k * dt / 2) @ forward

        backward = np.eye(dim, dtype=complex)
        for h_k in reversed(matrix_terms):
            backward = expm(-1j * h_k * dt / 2) @ backward

        step_unitary = backward @ forward

        for _ in range(steps):
            result = step_unitary @ result

        return result

    def run(
        self,
        terms: HamiltonianInput,
        t: float,
        **params: Any,
    ) -> EvolutionResult:
        representation = _result_representation(params)
        steps = _step_count(params)
        labels = term_labels(terms)
        formula_operations = 2 * steps * len(labels)
        merged_operations = 2 * steps * (len(labels) - 1) + 1
        costs = EvolutionCosts(
            formula_level_pauli_operations=formula_operations,
            adjacent_merged_pauli_operations=merged_operations,
        )
        if isinstance(terms, PauliHamiltonian):
            raw_sequence = trotter_operation_sequence(terms, t, steps=steps, order=2)
            sequence = raw_sequence.compact_adjacent()
            circuit = sequence.compile_reference()
            costs = EvolutionCosts(
                formula_level_pauli_operations=len(raw_sequence.operations),
                adjacent_merged_pauli_operations=len(sequence.operations),
                compiled_one_qubit_gates=circuit.one_qubit_gates,
                compiled_two_qubit_gates=circuit.two_qubit_gates,
                circuit_depth=circuit.depth,
            )
            output = _select_output(
                representation=representation,
                unitary_factory=lambda: self.evolve(terms, t, steps=steps),
                sequence=sequence,
                circuit=circuit,
            )
        else:
            _require_dense_unitary_output(representation)
            output = self.evolve(terms, t, steps=steps)
        return _trotter_result(
            method=self,
            terms=terms,
            t=t,
            steps=steps,
            labels=labels,
            output=output,
            representation=representation,
            costs=costs,
        )


@register("trotter_s4")
class TrotterFourthOrder(EvolutionMethod):
    """Suzuki's fourth-order fractal product formula."""

    description = (
        "Fourth-order Suzuki formula: "
        "[S2(p dt)^2 S2((1-4p) dt) S2(p dt)^2]^n, p = 1/(4 - 4^(1/3))"
    )
    source = "openqevo"
    order = 4

    def _cycles(self) -> tuple[tuple[float, float], ...]:
        return composition_cycles(self.order)

    def evolve(
        self,
        terms: HamiltonianInput,
        t: float,
        **params: Any,
    ) -> NDArray[np.complexfloating]:
        """Approximate exp(-i H t) with a composition of second-order stages.

        Parameters
        ----------
        terms : list of ndarray
            Hermitian matrices H_k where H = sum(terms).
        t : float
            Total evolution time.
        **params
            steps : int
                Number of composed steps (required).
        """
        steps = _step_count(params)
        matrix_terms = dense_terms(terms)
        dt = t / steps
        step_unitary = np.eye(matrix_terms[0].shape[0], dtype=complex)
        for forward, reverse in self._cycles():
            for h_k in matrix_terms:
                step_unitary = expm(-1j * h_k * forward * dt) @ step_unitary
            for h_k in reversed(matrix_terms):
                step_unitary = expm(-1j * h_k * reverse * dt) @ step_unitary
        return np.linalg.matrix_power(step_unitary, steps)

    def run(
        self,
        terms: HamiltonianInput,
        t: float,
        **params: Any,
    ) -> EvolutionResult:
        representation = _result_representation(params)
        steps = _step_count(params)
        labels = term_labels(terms)
        sweeps = 2 * len(self._cycles()) * steps
        costs = EvolutionCosts(
            formula_level_pauli_operations=sweeps * len(labels),
            adjacent_merged_pauli_operations=sweeps * (len(labels) - 1) + 1,
        )
        if isinstance(terms, PauliHamiltonian):
            raw_sequence = trotter_operation_sequence(
                terms, t, steps=steps, order=self.order, cycles=self._cycles()
            )
            sequence = raw_sequence.compact_adjacent()
            circuit = sequence.compile_reference()
            costs = EvolutionCosts(
                formula_level_pauli_operations=len(raw_sequence.operations),
                adjacent_merged_pauli_operations=len(sequence.operations),
                compiled_one_qubit_gates=circuit.one_qubit_gates,
                compiled_two_qubit_gates=circuit.two_qubit_gates,
                circuit_depth=circuit.depth,
            )
            output = _select_output(
                representation=representation,
                unitary_factory=lambda: self.evolve(terms, t, steps=steps),
                sequence=sequence,
                circuit=circuit,
            )
        else:
            _require_dense_unitary_output(representation)
            output = self.evolve(terms, t, steps=steps)
        return _trotter_result(
            method=self,
            terms=terms,
            t=t,
            steps=steps,
            labels=labels,
            output=output,
            representation=representation,
            costs=costs,
        )


@register("trotter_s8")
class TrotterEighthOrder(TrotterFourthOrder):
    """Maležič-Ostmeyer 21-stage eighth-order composition."""

    description = (
        "Eighth-order composition of 21 second-order stages "
        "(Maležič & Ostmeyer, arXiv:2611.27896, Table III)"
    )
    order = 8


@register("trotter_s8_q30")
class TrotterEighthOrderGeneric(TrotterFourthOrder):
    """Maležič-Ostmeyer generic 30-cycle eighth-order scheme."""

    description = (
        "Eighth-order 30-cycle scheme with unequal forward and reverse sweeps "
        "(Maležič & Ostmeyer, arXiv:2611.27896, Table IV)"
    )
    order = 8

    def _cycles(self) -> tuple[tuple[float, float], ...]:
        return MALEZIC_OSTMEYER8_Q30_CYCLES


@register("trotter_s2_corrected")
class TrotterSecondOrderCorrected(EvolutionMethod):
    """Second-order formula with a once-per-run symplectic corrector."""

    description = (
        "e^C [S2(dt)]^n e^-C for H = A + V, C = (dt^2/24)[A, V] "
        "(Bagherimehrab et al., arXiv:2409.08265)"
    )
    source = "openqevo"
    order = 2

    def evolve(
        self,
        terms: HamiltonianInput,
        t: float,
        **params: Any,
    ) -> NDArray[np.complexfloating]:
        """Approximate exp(-i H t) for a PauliHamiltonian H = A + V.

        Parameters
        ----------
        terms : PauliHamiltonian
            Hamiltonian; A is the reference group, V the remaining terms.
        t : float
            Total evolution time.
        **params
            steps : int
                Number of second-order steps (required).
            reference_term_indices : sequence of int
                Indices of A; defaults to the diagonal (I/Z) terms.
        """
        return self._sequence(terms, t, params).to_unitary()

    def run(
        self,
        terms: HamiltonianInput,
        t: float,
        **params: Any,
    ) -> EvolutionResult:
        representation = _result_representation(params)
        raw_sequence = self._sequence(terms, t, params)
        sequence = raw_sequence.compact_adjacent()
        circuit = sequence.compile_reference()
        costs = EvolutionCosts(
            formula_level_pauli_operations=len(raw_sequence.operations),
            adjacent_merged_pauli_operations=len(sequence.operations),
            compiled_one_qubit_gates=circuit.one_qubit_gates,
            compiled_two_qubit_gates=circuit.two_qubit_gates,
            circuit_depth=circuit.depth,
        )
        output = _select_output(
            representation=representation,
            unitary_factory=raw_sequence.to_unitary,
            sequence=sequence,
            circuit=circuit,
        )
        return _trotter_result(
            method=self,
            terms=terms,
            t=t,
            steps=raw_sequence.metadata["steps"],
            labels=term_labels(terms),
            output=output,
            representation=representation,
            costs=costs,
            extra_parameters={
                "reference_term_indices": raw_sequence.metadata[
                    "reference_term_indices"
                ]
            },
        )

    def _sequence(
        self, terms: HamiltonianInput, t: float, params: dict[str, Any]
    ) -> Any:
        if not isinstance(terms, PauliHamiltonian):
            raise TypeError(f"{self.name} requires a PauliHamiltonian.")
        steps = _step_count(params)
        reference = _reference_indices(terms, params, len(terms.terms))
        return corrected_trotter_operation_sequence(
            terms, t, steps=steps, reference_indices=reference, order=self.order
        )


@register("trotter_s4_corrected")
class TrotterFourthOrderCorrected(TrotterSecondOrderCorrected):
    """Suzuki fourth-order formula with a once-per-run symplectic corrector."""

    description = (
        "e^C [S4(dt)]^n e^-C for H = A + V, C = c dt^4 [A,[A,[A, V]]] "
        "(Bagherimehrab et al., arXiv:2409.08265, Proposition 2)"
    )
    order = 4


@register("exact")
class ExactEvolution(EvolutionMethod):
    """Exact time evolution via direct matrix exponentiation.

    Useful as a reference for benchmarking approximation methods.
    """

    description = "Exact exp(-i H t) via scipy.linalg.expm (reference only)"
    source = "openqevo"

    def evolve(
        self,
        terms: HamiltonianInput,
        t: float,
        **params: Any,
    ) -> NDArray[np.complexfloating]:
        matrix_terms = dense_terms(terms)
        h_total = np.sum(np.stack(matrix_terms), axis=0)
        return expm(-1j * h_total * t)

    def run(
        self,
        terms: HamiltonianInput,
        t: float,
        **params: Any,
    ) -> EvolutionResult:
        representation = _result_representation(params)
        if representation != "unitary":
            raise ValueError("Exact evolution supports only unitary result output.")
        output = self.evolve(terms, t, **params)
        return EvolutionResult(
            output=output,
            representation="unitary",
            method_name=self.name,
            implementation=implementation_provenance(self.source),
            parameters={"evolution_time": float(t)},
            costs=EvolutionCosts(
                formula_level_pauli_operations=0,
                adjacent_merged_pauli_operations=0,
            ),
            hamiltonian=hamiltonian_provenance(terms),
            environment=runtime_environment(),
            limitations=self._limitations(),
        )


def _step_count(params: dict[str, Any]) -> int:
    steps = params.get("steps")
    if steps is None:
        raise TypeError("'steps' is a required parameter.")
    try:
        count = operator.index(steps)
    except TypeError as exc:
        raise TypeError("'steps' must be an integer.") from exc
    if count < 1:
        raise ValueError("Number of steps must be at least 1.")
    return count


def _trotter_result(
    *,
    method: EvolutionMethod,
    terms: HamiltonianInput,
    t: float,
    steps: int,
    labels: tuple[str, ...],
    output: Any,
    representation: str,
    costs: EvolutionCosts,
    extra_parameters: dict[str, Any] | None = None,
) -> EvolutionResult:
    return EvolutionResult(
        output=output,
        representation=representation,
        method_name=method.name,
        implementation=implementation_provenance(method.source),
        parameters={
            "evolution_time": float(t),
            "steps": steps,
            "term_order": list(labels),
            **(extra_parameters or {}),
        },
        costs=costs,
        hamiltonian=hamiltonian_provenance(terms),
        environment=runtime_environment(),
        limitations=method._limitations(),
    )


def _result_representation(params: dict[str, Any]) -> str:
    representation = params.pop("representation", "unitary")
    if representation not in {"unitary", "operations", "circuit"}:
        raise ValueError(
            "'representation' must be 'unitary', 'operations', or 'circuit'."
        )
    return str(representation)


def _select_output(
    *,
    representation: str,
    unitary_factory: Any,
    sequence: Any,
    circuit: Any,
) -> Any:
    if representation == "unitary":
        return unitary_factory()
    if representation == "operations":
        return sequence
    return circuit


def _require_dense_unitary_output(representation: str) -> None:
    if representation != "unitary":
        raise TypeError(
            "Scalable operation and circuit outputs require PauliHamiltonian input."
        )
