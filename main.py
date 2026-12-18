
# ============================================================
# AI-ASSISTED QUANTUM ERROR CORRECTION
# Steane 7-Qubit Code
# Deep-Space Communication Simulation
# ============================================================

import numpy as np
import matplotlib.pyplot as plt

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit.quantum_info import Statevector, state_fidelity

# ------------------------------------------------------------
# 1. CONFIGURATION
# ------------------------------------------------------------

SHOTS = 4096
ERROR_PROBABILITY = 0.02
DISTANCE_MAX = 2e8

simulator = AerSimulator()

np.random.seed(42)

# ------------------------------------------------------------
# 2. STEANE 7-QUBIT CODE
# ------------------------------------------------------------

def create_steane_code():
    """
    Construct the Steane [[7,1,3]] encoding circuit.

    This is a simplified encoding example.
    """

    qc = QuantumCircuit(7)

    # Prepare logical input |0>
    qc.h([4, 5, 6])

    # Encoding operations
    qc.cx(4, 0)
    qc.cx(4, 1)
    qc.cx(5, 0)
    qc.cx(5, 2)
    qc.cx(6, 1)
    qc.cx(6, 2)

    return qc


# ------------------------------------------------------------
# 3. QUANTUM NOISE MODEL
# ------------------------------------------------------------

def apply_bit_flip(qc, probability):
    """Apply simulated bit-flip errors."""

    for qubit in range(7):
        if np.random.random() < probability:
            qc.x(qubit)

    return qc


def apply_phase_flip(qc, probability):
    """Apply simulated phase-flip errors."""

    for qubit in range(7):
        if np.random.random() < probability:
            qc.z(qubit)

    return qc


# ------------------------------------------------------------
# 4. SYNDROME EXTRACTION
# ------------------------------------------------------------

def extract_syndrome(error_pattern):
    """
    Compute three classical parity checks
    for a Steane-code bit-flip error pattern.
    """

    H = np.array([
        [1, 1, 1, 1, 0, 0, 0],
        [1, 1, 0, 0, 1, 1, 0],
        [1, 0, 1, 0, 1, 0, 1]
    ])

    syndrome = H @ error_pattern % 2

    return syndrome


# ------------------------------------------------------------
# 5. ERROR CORRECTION
# ------------------------------------------------------------

def correct_error(error_pattern):
    """Identify and correct a single bit-flip error."""

    syndrome = extract_syndrome(error_pattern)

    H = np.array([
        [1, 1, 1, 1, 0, 0, 0],
        [1, 1, 0, 0, 1, 1, 0],
        [1, 0, 1, 0, 1, 0, 1]
    ])

    for qubit in range(7):

        if np.array_equal(
            syndrome,
            H[:, qubit]
        ):

            error_pattern[qubit] ^= 1
            break

    return error_pattern


# ------------------------------------------------------------
# 6. MONTE CARLO ERROR SIMULATION
# ------------------------------------------------------------

def simulate_qec(trials=10000, p=0.02):

    logical_errors = 0
    physical_errors = 0

    for _ in range(trials):

        errors = (
            np.random.random(7) < p
        ).astype(int)

        physical_errors += np.sum(errors)

        corrected = correct_error(
            errors.copy()
        )

        if np.any(corrected):
            logical_errors += 1

    logical_error_rate = logical_errors / trials

    physical_error_rate = (
        physical_errors / (7 * trials)
    )

    return physical_error_rate, logical_error_rate


# ------------------------------------------------------------
# 7. DISTANCE-DEPENDENT COMMUNICATION MODEL
# ------------------------------------------------------------

def channel_error_probability(distance):

    """
    Illustrative phenomenological noise model.

    This is not a validated optical deep-space channel model.
    """

    return ERROR_PROBABILITY * (
        1 - np.exp(-distance / DISTANCE_MAX)
    )


def fidelity_model(distance, corrected=False):

    p = channel_error_probability(distance)

    physical_fidelity = np.exp(-3 * p)

    if corrected:
        # Illustrative effective logical-noise model.
        return np.exp(-10 * p**2)

    return physical_fidelity


# ------------------------------------------------------------
# 8. RUN SIMULATION
# ------------------------------------------------------------

print("Running Quantum Error Correction Simulation...")

physical_rate, logical_rate = simulate_qec(
    trials=10000,
    p=ERROR_PROBABILITY
)

print("\n--- QEC RESULTS ---")

print(
    f"Physical error rate: {physical_rate:.6f}"
)

print(
    f"Residual logical error rate: {logical_rate:.6f}"
)

# ------------------------------------------------------------
# 9. DISTANCE VS FIDELITY
# ------------------------------------------------------------

distances = np.linspace(
    0,
    DISTANCE_MAX,
    500
)

fidelity_without = [
    fidelity_model(d, False)
    for d in distances
]

fidelity_with = [
    fidelity_model(d, True)
    for d in distances
]

# ------------------------------------------------------------
# 10. VISUALIZATION
# ------------------------------------------------------------

fig, axes = plt.subplots(2, 2, figsize=(13, 9))

# Fidelity versus distance

axes[0, 0].plot(
    distances,
    fidelity_without,
    label="Without QEC"
)

axes[0, 0].plot(
    distances,
    fidelity_with,
    label="With illustrative QEC model"
)

axes[0, 0].set_title(
    "Quantum Fidelity vs Communication Distance"
)

axes[0, 0].set_xlabel("Distance")
axes[0, 0].set_ylabel("Fidelity")

axes[0, 0].legend()
axes[0, 0].grid(alpha=0.3)

# Error rate comparison

axes[0, 1].bar(
    ["Physical", "Residual logical"],
    [physical_rate, logical_rate]
)

axes[0, 1].set_title(
    "Error Rate Comparison"
)

# Syndrome example

example_error = np.array(
    [0, 1, 0, 0, 0, 0, 0]
)

syndrome = extract_syndrome(
    example_error
)

axes[1, 0].bar(
    ["S1", "S2", "S3"],
    syndrome
)

axes[1, 0].set_title(
    "Example Error Syndrome"
)

# Qubit fidelity illustration

time = np.arange(50)

original = np.exp(-0.025 * time)

corrected = np.exp(-0.008 * time)

axes[1, 1].plot(
    time,
    original,
    label="Without correction"
)

axes[1, 1].plot(
    time,
    corrected,
    label="With correction"
)

axes[1, 1].set_title(
    "Illustrative Qubit Fidelity Evolution"
)

axes[1, 1].set_xlabel("Time steps")
axes[1, 1].set_ylabel("Fidelity")

axes[1, 1].legend()
axes[1, 1].grid(alpha=0.3)

plt.tight_layout()

plt.savefig(
    "quantum_error_correction.png",
    dpi=300
)

plt.show()

print("\nSimulation completed.")
