#!/bin/bash

# ============================================================
# Execution configuration
# ============================================================

EXECUTABLE="./bin/parallel_3D"

MPI_LAUNCHER="mpirun"
MPI_ARGS=()

RESULTS_DIR="results_local"

BUILD_JOBS=8
REPETITIONS=3

RESUME=1

# Avoid multithreaded BLAS inside MPI processes
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1

# ============================================================
# Computational workload restrictions
# ============================================================

MAX_FINE_UNKNOWNS_PER_RANK=2500000


# ============================================================
# Enable / disable campaigns
# ============================================================

RUN_VALIDATION=1
RUN_SPATIAL_CONVERGENCE=1
RUN_PERFORMANCE=1
RUN_WEAK_SCALING=1
RUN_DECOMPOSITION=1

# ============================================================
# Numerical parameters
# ============================================================

PERFORMANCE_RHS=0
PERFORMANCE_TOL=1e-8
PERFORMANCE_MAXIT=5000

VALIDATION_RHS=1
VALIDATION_TOL=1e-12
VALIDATION_MAXIT=5000

# ============================================================
# Coarse-grid restrictions
# ============================================================

MAX_COARSE_UNKNOWNS=3375

# ============================================================
# Numerical validation
# ============================================================

VALIDATION_GRID_SIZES=(31 63)

VALIDATION_PROCESS_COUNTS=(1 2 4 8)

VALIDATION_COARSENING_FACTORS=(4 8)

# ============================================================
# Spatial convergence
# ============================================================

CONVERGENCE_GRID_SIZES=(15 31 63 127)

CONVERGENCE_RANKS=8

CONVERGENCE_COARSENING_FACTORS=(4 8 16 32)

# ============================================================
# Unified performance campaign
# ============================================================

GRID_SIZES=(31 63 127)

declare -A PERFORMANCE_PROCESS_COUNTS=(
    [31]="1 2 4 8"
    [63]="1 2 4 8"
    [127]="2 4 8"
)

OVERLAP_OPTIONS=(0 1)

COARSE_OPTIONS=(0 1)

COARSENING_FACTORS=(4 8 16 32 64)

# ============================================================
# Weak scaling
# ============================================================

WEAK_SCALING_LOCAL_INTERVALS=32

WEAK_SCALING_PROCESS_COUNTS=(1 2 4 8)

WEAK_SCALING_COARSENING_FACTORS=(8 16 32)

# ============================================================
# Processor decomposition sensitivity
# ============================================================

DECOMPOSITION_GRID_SIZES=(63)

DECOMPOSITION_PROCESS_COUNTS=(4 8)

DECOMPOSITION_COARSENING_FACTORS=(8)