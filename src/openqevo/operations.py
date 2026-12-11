"""Scalable Pauli-evolution operations and a deterministic reference compiler.

The dense matrix API remains useful for small-system validation.  This module
provides the representation used when materializing a full unitary would be
inappropriate: an ordered sequence of Pauli rotations with an explicit
``exp(-i * coefficient * time * P)`` convention.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from numbers import Integral, Real
from typing import Any

import numpy as np
from numpy.typing import NDArray

from openqevo.hamiltonian import PauliHamiltonian, PauliTerm
from openqevo.workloads import _pauli_commutator, pauli_words_commute

OPERATION_SEQUENCE_SCHEMA_VERSION = "openqevo-operation-sequence/v1"
REFERENCE_CIRCUIT_SCHEMA_VERSION = "openqevo-reference-circuit/v1"


@dataclass(frozen=True, slots=True)
class PauliEvolutionOperation:
    """One operation with unitary ``exp(-i * coefficient * time * P)``.

    ``rotation_angle`` follows the common Pauli-rotation convention
    ``R_P(theta) = exp(-i * theta * P / 2)`` and therefore equals
    ``2 * coefficient * time``.
    """

    term_index: int
    coefficient: float
    pauli_word: str
    qubit_order: tuple[int, ...] | Sequence[int]
    time: float

    def __post_init__(self) -> None:
        if isinstance(self.term_index, bool) or not isinstance(
            self.term_index, Integral
        ):
            raise TypeError("'term_index' must be an integer.")
        if self.term_index < 0:
            raise ValueError("'term_index' must be non-negative.")
        if isinstance(self.coefficient, bool) or not isinstance(self.coefficient, Real):
            raise TypeError("'coefficient' must be a real number.")
        coefficient = float(self.coefficient)
        if not math.isfinite(coefficient) or coefficient == 0:
            raise ValueError("'coefficient' must be finite and non-zero.")
        if isinstance(self.time, bool) or not isinstance(self.time, Real):
            raise TypeError("'time' must be a real number.")
        time = float(self.time)
        if not math.isfinite(time):
            raise ValueError("'time' must be finite.")

        # Reuse the canonical term validation for Pauli labels and ordering.
        validated = PauliTerm(
            coefficient=coefficient,
            pauli_word=self.pauli_word,
            qubit_order=tuple(self.qubit_order),
        )
        object.__setattr__(self, "term_index", int(self.term_index))
        object.__setattr__(self, "coefficient", coefficient)
        object.__setattr__(self, "qubit_order", validated.qubit_order or ())
        object.__setattr__(self, "time", time)

    @property
    def n_qubits(self) -> int:
        return len(self.pauli_word)

    @property
    def rotation_angle(self) -> float:
        """Angle in ``R_P(theta) = exp(-i theta P / 2)`` convention."""
        return 2.0 * self.coefficient * self.time

    @property
    def active_qubits(self) -> tuple[int, ...]:
        labels = dict(zip(self.qubit_order, self.pauli_word))
        return tuple(qubit for qubit in range(self.n_qubits) if labels[qubit] != "I")

    def to_matrix(self) -> NDArray[np.complex128]:
        """Materialize the operation for small-system validation only."""
        pauli = PauliTerm(
            coefficient=1.0,
            pauli_word=self.pauli_word,
            qubit_order=self.qubit_order,
        ).to_matrix()
        angle = self.coefficient * self.time
        identity = np.eye(2**self.n_qubits, dtype=complex)
        return np.asarray(
            math.cos(angle) * identity - 1j * math.sin(angle) * pauli,
            dtype=complex,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "term_index": self.term_index,
            "coefficient": self.coefficient,
            "pauli_word": self.pauli_word,
            "qubit_order": list(self.qubit_order),
            "time": self.time,
            "rotation_angle": self.rotation_angle,
        }


@dataclass(frozen=True, slots=True)
class GateOperation:
    """One gate in the backend-independent reference circuit."""

    name: str
    qubits: tuple[int, ...] | Sequence[int]
    angle: float | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name:
            raise ValueError("Gate 'name' must be a non-empty string.")
        qubits = tuple(self.qubits)
        if not qubits:
            raise ValueError("A gate must act on at least one qubit.")
        if any(
            isinstance(qubit, bool) or not isinstance(qubit, Integral)
            for qubit in qubits
        ):
            raise TypeError("Gate qubits must be integers.")
        qubits = tuple(int(qubit) for qubit in qubits)
        if any(qubit < 0 for qubit in qubits) or len(set(qubits)) != len(qubits):
            raise ValueError("Gate qubits must be unique and non-negative.")
        angle = self.angle
        if angle is not None:
            angle = float(angle)
            if not math.isfinite(angle):
                raise ValueError("Gate angle must be finite.")
        object.__setattr__(self, "qubits", qubits)
        object.__setattr__(self, "angle", angle)

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {"name": self.name, "qubits": list(self.qubits)}
        if self.angle is not None:
            payload["angle"] = self.angle
        return payload


@dataclass(frozen=True, slots=True)
class ReferenceCircuit:
    """Circuit compiled to the fixed ``H/S/Sdg/RZ/CX`` logical basis."""

    n_qubits: int
    gates: tuple[GateOperation, ...] | Sequence[GateOperation]
    global_phase: float = 0.0
    basis: tuple[str, ...] = ("h", "s", "sdg", "rz", "cx")

    def __post_init__(self) -> None:
        if isinstance(self.n_qubits, bool) or not isinstance(self.n_qubits, Integral):
            raise TypeError("'n_qubits' must be an integer.")
        if self.n_qubits < 1:
            raise ValueError("'n_qubits' must be at least 1.")
        gates = tuple(self.gates)
        if any(not isinstance(gate, GateOperation) for gate in gates):
            raise TypeError("'gates' must contain GateOperation values.")
        if any(max(gate.qubits) >= self.n_qubits for gate in gates):
            raise ValueError("A gate references a qubit outside the circuit.")
        phase = float(self.global_phase)
        if not math.isfinite(phase):
            raise ValueError("'global_phase' must be finite.")
        object.__setattr__(self, "n_qubits", int(self.n_qubits))
        object.__setattr__(self, "gates", gates)
        object.__setattr__(self, "global_phase", phase)

    @property
    def one_qubit_gates(self) -> int:
        return sum(len(gate.qubits) == 1 for gate in self.gates)

    @property
    def two_qubit_gates(self) -> int:
        return sum(len(gate.qubits) == 2 for gate in self.gates)

    @property
    def depth(self) -> int:
        """ASAP depth under gate-order and shared-qubit dependencies."""
        last_layer = [0] * self.n_qubits
        maximum = 0
        for gate in self.gates:
            layer = 1 + max(last_layer[qubit] for qubit in gate.qubits)
            for qubit in gate.qubits:
                last_layer[qubit] = layer
            maximum = max(maximum, layer)
        return maximum

    @property
    def sha256(self) -> str:
        return _json_sha256(self.to_dict())

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": REFERENCE_CIRCUIT_SCHEMA_VERSION,
            "n_qubits": self.n_qubits,
            "basis": list(self.basis),
            "global_phase": self.global_phase,
            "gates": [gate.to_dict() for gate in self.gates],
            "resources": {
                "one_qubit_gates": self.one_qubit_gates,
                "two_qubit_gates": self.two_qubit_gates,
                "depth": self.depth,
            },
        }


@dataclass(frozen=True, slots=True)
class OperationSequence:
    """Ordered, serializable Pauli-evolution operations."""

    n_qubits: int
    operations: tuple[PauliEvolutionOperation, ...] | Sequence[PauliEvolutionOperation]
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if isinstance(self.n_qubits, bool) or not isinstance(self.n_qubits, Integral):
            raise TypeError("'n_qubits' must be an integer.")
        if self.n_qubits < 1:
            raise ValueError("'n_qubits' must be at least 1.")
        operations = tuple(self.operations)
        if any(
            not isinstance(operation, PauliEvolutionOperation)
            for operation in operations
        ):
            raise TypeError("'operations' must contain PauliEvolutionOperation values.")
        if any(operation.n_qubits != self.n_qubits for operation in operations):
            raise ValueError("Every operation must use the sequence qubit count.")
        if not isinstance(self.metadata, Mapping):
            raise TypeError("'metadata' must be a mapping.")
        metadata = _json_compatible(dict(self.metadata))
        object.__setattr__(self, "n_qubits", int(self.n_qubits))
        object.__setattr__(self, "operations", operations)
        object.__setattr__(self, "metadata", metadata)

    @property
    def sha256(self) -> str:
        return _json_sha256(self.to_dict())

    def compact_adjacent(self, *, atol: float = 1e-15) -> OperationSequence:
        """Merge adjacent rotations generated by the same Hamiltonian term."""
        compacted: list[PauliEvolutionOperation] = []
        for operation in self.operations:
            if compacted and _same_generator(compacted[-1], operation):
                previous = compacted.pop()
                combined_time = previous.time + operation.time
                if not math.isclose(combined_time, 0.0, abs_tol=atol):
                    compacted.append(
                        PauliEvolutionOperation(
                            term_index=previous.term_index,
                            coefficient=previous.coefficient,
                            pauli_word=previous.pauli_word,
                            qubit_order=previous.qubit_order,
                            time=combined_time,
                        )
                    )
            elif not math.isclose(operation.time, 0.0, abs_tol=atol):
                compacted.append(operation)
        metadata = dict(self.metadata)
        metadata["compaction"] = "adjacent-identical-generators"
        metadata["uncompacted_operations"] = len(self.operations)
        return OperationSequence(self.n_qubits, tuple(compacted), metadata)

    def compile_reference(self) -> ReferenceCircuit:
        """Compile Pauli rotations to the documented all-to-all logical basis."""
        gates: list[GateOperation] = []
        global_phase = 0.0
        for operation in self.operations:
            labels = dict(zip(operation.qubit_order, operation.pauli_word))
            active = operation.active_qubits
            if not active:
                global_phase -= operation.coefficient * operation.time
                continue

            for qubit in active:
                label = labels[qubit]
                if label == "X":
                    gates.append(GateOperation("h", (qubit,)))
                elif label == "Y":
                    gates.append(GateOperation("sdg", (qubit,)))
                    gates.append(GateOperation("h", (qubit,)))

            for control, target in zip(active, active[1:]):
                gates.append(GateOperation("cx", (control, target)))
            gates.append(
                GateOperation("rz", (active[-1],), angle=operation.rotation_angle)
            )
            for control, target in reversed(tuple(zip(active, active[1:]))):
                gates.append(GateOperation("cx", (control, target)))

            for qubit in active:
                label = labels[qubit]
                if label == "X":
                    gates.append(GateOperation("h", (qubit,)))
                elif label == "Y":
                    gates.append(GateOperation("h", (qubit,)))
                    gates.append(GateOperation("s", (qubit,)))

        return ReferenceCircuit(
            n_qubits=self.n_qubits,
            gates=tuple(gates),
            global_phase=global_phase,
        )

    def to_unitary(self) -> NDArray[np.complex128]:
        """Materialize the sequence for validation; not a scalable execution path."""
        result = np.eye(2**self.n_qubits, dtype=complex)
        for operation in self.operations:
            result = operation.to_matrix() @ result
        return np.asarray(result, dtype=complex)

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": OPERATION_SEQUENCE_SCHEMA_VERSION,
            "n_qubits": self.n_qubits,
            "operations": [operation.to_dict() for operation in self.operations],
            "metadata": dict(self.metadata),
        }


# Suzuki's fourth-order formula S4(dt) = S2(p dt)^2 S2((1 - 4p) dt) S2(p dt)^2,
# p = 1/(4 - 4^(1/3)) (Childs et al., arXiv:1912.08854, Sec. 2.3).
_SUZUKI4_P = 1.0 / (4.0 - 4.0 ** (1.0 / 3.0))
SUZUKI4_STAGES = (
    _SUZUKI4_P,
    _SUZUKI4_P,
    1.0 - 4.0 * _SUZUKI4_P,
    _SUZUKI4_P,
    _SUZUKI4_P,
)

# Maležič & Ostmeyer's 21-stage eighth-order composition: w_j = 2 c_j with c_j
# from Table III (tab:scheme_q21) of arXiv:2611.27896v1; palindromic.
_MO8_HALF = (
    0.041644811759980006,
    0.082401316690625129,
    -0.100053679877075558,
    0.056276640904364281,
    0.054789293427501641,
    0.052417975744997715,
    0.202143137014514557,
    -0.156387050011859596,
    0.047476878333309942,
    0.077958103121855915,
    -0.217334854216428036,
)
MALEZIC_OSTMEYER8_STAGES = tuple(
    2.0 * c for c in _MO8_HALF + tuple(reversed(_MO8_HALF[:-1]))
)
COMPOSITION_STAGES = {2: (1.0,), 4: SUZUKI4_STAGES, 8: MALEZIC_OSTMEYER8_STAGES}

# Maležič & Ostmeyer's generic 30-cycle eighth-order scheme, Table IV
# (tab:scheme_q30) of arXiv:2611.27896v1. Not a composition: cycle j is a forward
# sweep at c_j dt then a reversed sweep at d_j dt, with d_j = c_{31-j}.
_MO8_Q30_C = (
    0.026395999625833815,
    -0.23368437975842105,
    -0.34705147076356707,
    -0.27449310945515354,
    0.061094592879806627,
    0.08045281377441127,
    -0.06356881142069923,
    0.07902670077056428,
    0.05925856965371909,
    0.10102877833086324,
    -0.16472420248229291,
    -0.15355450390589895,
    0.1074858505569233,
    -0.1328670871737798,
    -0.07476098157092292,
    0.15360983412329224,
    0.024200829485005276,
    -0.15577166139729443,
    0.08989700156439544,
    0.18530949236760524,
    0.09320066610465938,
    0.0923334751956375,
    0.05072439654621247,
    0.057234606768893276,
    -0.11475317241414112,
    0.03362000528279792,
    0.21767280041177003,
    0.34459986864658837,
    0.28694967587741144,
    0.0711334223757796,
)
MALEZIC_OSTMEYER8_Q30_CYCLES = tuple(zip(_MO8_Q30_C, reversed(_MO8_Q30_C)))


def composition_cycles(order: int) -> tuple[tuple[float, float], ...]:
    """(forward, reverse) sweep fractions of dt for a composition of order 2, 4, 8."""
    return tuple((w / 2.0, w / 2.0) for w in COMPOSITION_STAGES[order])


def trotter_operation_sequence(
    hamiltonian: PauliHamiltonian,
    t: float,
    *,
    steps: int,
    order: int,
    cycles: Sequence[tuple[float, float]] | None = None,
) -> OperationSequence:
    """Build the exact ordered Pauli rotations for order 1, 2, 4, or 8 formulas.

    Each step is a list of cycles: a forward sweep over the terms at ``f * dt``
    then a reversed sweep at ``r * dt``. By default orders 2, 4 and 8 use the
    compositions in ``COMPOSITION_STAGES``; ``cycles`` overrides them.
    """
    if not isinstance(hamiltonian, PauliHamiltonian):
        raise TypeError("Operation output requires a canonical PauliHamiltonian.")
    if isinstance(steps, bool) or not isinstance(steps, Integral):
        raise TypeError("'steps' must be an integer.")
    if steps < 1:
        raise ValueError("'steps' must be at least 1.")
    if order != 1 and cycles is None and order not in COMPOSITION_STAGES:
        raise ValueError(
            "Native operation output supports Trotter order 1, 2, 4, or 8."
        )

    dt = float(t) / int(steps)
    indices = range(len(hamiltonian.terms))
    if cycles is None and order != 1:
        cycles = composition_cycles(order)
    schedule: list[tuple[int, float]] = []
    for _ in range(int(steps)):
        if order == 1:
            schedule.extend((index, dt) for index in indices)
            continue
        for forward, reverse in cycles:
            schedule.extend((index, forward * dt) for index in indices)
            schedule.extend((index, reverse * dt) for index in reversed(indices))

    operations = tuple(
        _operation_from_term(hamiltonian, term_index, operation_time)
        for term_index, operation_time in schedule
    )
    return OperationSequence(
        n_qubits=hamiltonian.n_qubits,
        operations=operations,
        metadata={
            "method_family": "trotter-suzuki",
            "order": order,
            "steps": int(steps),
            "evolution_time": float(t),
            "hamiltonian_sha256": hamiltonian.sha256,
        },
    )


# Bagherimehrab et al. Proposition 2 (prop:CPF4), Eq. (constants).
_S = 1.0 / (4.0 - 4.0 ** (1.0 / 3.0))
CPF4_CORRECTOR_CONSTANT = (
    7.0 / 5760.0 * (4.0 * _S**5 + (1.0 - 4.0 * _S) ** 5)
    + (_S * (1.0 - 2.0 * _S) * (1.0 - 3.0 * _S) * (1.0 - 4.0 * _S) * (1.0 - 5.0 * _S))
    / 72.0
)


def corrected_trotter_operation_sequence(
    hamiltonian: PauliHamiltonian,
    t: float,
    *,
    steps: int,
    reference_indices: Sequence[int],
    order: int = 2,
) -> OperationSequence:
    """Second- or fourth-order formula with a symplectic corrector, H = A + V.

    ``U = e^C S(dt)^steps e^-C`` with the reference terms A outermost
    (Bagherimehrab et al., arXiv:2409.08265): for order 2 ``S = S2`` and
    ``C = (dt^2/24)[A, V]`` (Sec. 3.2); for order 4 ``S`` is Suzuki's S4 and
    ``C = c dt^4 [A,[A,[A, V]]]`` (Proposition 2, ``CPF4_CORRECTOR_CONSTANT``).
    Each group must commute internally. ``e^C`` is applied as one product of
    Pauli rotations of the corrector's Pauli expansion; its splitting error is
    second order in C and is paid once per run.
    """
    if order not in {2, 4}:
        raise ValueError("Corrected formulas support order 2 or 4.")
    if not isinstance(hamiltonian, PauliHamiltonian):
        raise TypeError("Operation output requires a canonical PauliHamiltonian.")
    if isinstance(steps, bool) or not isinstance(steps, Integral) or steps < 1:
        raise ValueError("'steps' must be a positive integer.")
    reference = tuple(reference_indices)
    perturbation = tuple(
        index for index in range(len(hamiltonian.terms)) if index not in reference
    )
    if not perturbation:
        raise ValueError("The perturbation (non-reference) group must not be empty.")
    words = [term.pauli_word for term in hamiltonian.terms]
    for group in (reference, perturbation):
        if any(
            not pauli_words_commute(words[i], words[j])
            for position, i in enumerate(group)
            for j in group[position + 1 :]
        ):
            raise ValueError(
                "Reference and perturbation terms must each commute internally."
            )

    dt = float(t) / int(steps)
    ordered = reference + perturbation
    schedule: list[tuple[int, float]] = []
    for _ in range(int(steps)):
        for forward, reverse in composition_cycles(order):
            schedule.extend((index, forward * dt) for index in ordered)
            schedule.extend((index, reverse * dt) for index in reversed(ordered))
    s2_operations = [
        _operation_from_term(hamiltonian, index, time) for index, time in schedule
    ]

    def group_sum(group: tuple[int, ...]) -> dict[str, complex]:
        return {words[i]: complex(hamiltonian.terms[i].coefficient) for i in group}

    # The nested commutator is iK with K Hermitian, so e^C = exp(-i (-scale) K).
    a_terms = group_sum(reference)
    commutator = _pauli_commutator(a_terms, group_sum(perturbation))
    if order == 2:
        corrector_time = dt * dt / 24.0
    else:
        commutator = _pauli_commutator(a_terms, _pauli_commutator(a_terms, commutator))
        corrector_time = CPF4_CORRECTOR_CONSTANT * dt**4
    corrector = [(word, value.imag) for word, value in commutator.items()]
    corrector = [(word, k) for word, k in corrector if abs(k) > 1e-14]
    qubit_order = hamiltonian.terms[0].qubit_order or ()
    corrector_operations = [
        PauliEvolutionOperation(
            term_index=len(words) + position,
            coefficient=k,
            pauli_word=word,
            qubit_order=qubit_order,
            time=-corrector_time,
        )
        for position, (word, k) in enumerate(corrector)
    ]
    inverse = [
        PauliEvolutionOperation(
            term_index=op.term_index,
            coefficient=op.coefficient,
            pauli_word=op.pauli_word,
            qubit_order=op.qubit_order,
            time=corrector_time,
        )
        for op in reversed(corrector_operations)
    ]
    return OperationSequence(
        n_qubits=hamiltonian.n_qubits,
        operations=tuple(inverse + s2_operations + corrector_operations),
        metadata={
            "method_family": "corrected-trotter-suzuki",
            "order": order,
            "steps": int(steps),
            "evolution_time": float(t),
            "hamiltonian_sha256": hamiltonian.sha256,
            "reference_term_indices": list(reference),
            "corrector_terms": [
                {"term_index": len(words) + position, "pauli_word": w, "coefficient": k}
                for position, (w, k) in enumerate(corrector)
            ],
        },
    )


def sampled_operation_sequence(
    hamiltonian: PauliHamiltonian,
    t: float,
    *,
    sampled_sequence: Sequence[int],
) -> OperationSequence:
    """Build qDRIFT rotations for an already sampled term-index sequence."""
    if not isinstance(hamiltonian, PauliHamiltonian):
        raise TypeError("Operation output requires a canonical PauliHamiltonian.")
    sequence = tuple(int(index) for index in sampled_sequence)
    if not sequence:
        raise ValueError("'sampled_sequence' must contain at least one term index.")
    if any(index < 0 or index >= len(hamiltonian.terms) for index in sequence):
        raise ValueError("'sampled_sequence' contains an out-of-range term index.")

    probabilities = np.array(
        [abs(term.coefficient) for term in hamiltonian.terms], dtype=float
    )
    probabilities /= probabilities.sum()
    dt = float(t) / len(sequence)
    operations = tuple(
        _operation_from_term(
            hamiltonian,
            index,
            dt / float(probabilities[index]),
        )
        for index in sequence
    )
    return OperationSequence(
        n_qubits=hamiltonian.n_qubits,
        operations=operations,
        metadata={
            "method_family": "qdrift",
            "samples": len(sequence),
            "evolution_time": float(t),
            "hamiltonian_sha256": hamiltonian.sha256,
        },
    )


def _operation_from_term(
    hamiltonian: PauliHamiltonian,
    term_index: int,
    operation_time: float,
) -> PauliEvolutionOperation:
    term = hamiltonian.terms[term_index]
    return PauliEvolutionOperation(
        term_index=term_index,
        coefficient=term.coefficient,
        pauli_word=term.pauli_word,
        qubit_order=term.qubit_order or (),
        time=operation_time,
    )


def _same_generator(
    left: PauliEvolutionOperation,
    right: PauliEvolutionOperation,
) -> bool:
    return (
        left.term_index == right.term_index
        and left.pauli_word == right.pauli_word
        and left.qubit_order == right.qubit_order
        and left.coefficient == right.coefficient
    )


def _json_sha256(payload: Mapping[str, Any]) -> str:
    encoded = (
        json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n"
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _json_compatible(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(key): _json_compatible(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_json_compatible(item) for item in value]
    if isinstance(value, np.generic):
        return value.item()
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    raise TypeError(f"Value of type {type(value).__name__!r} is not JSON-compatible.")
