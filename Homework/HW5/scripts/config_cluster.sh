#!/bin/bash
# ==========================================================
# Enable or disable experiments
# ==========================================================

RUN_JACOBI_CONVERGENCE=1
RUN_JPCG_CONVERGENCE=1
RUN_PARALLEL_VALIDATION=1
RUN_SPATIAL_CONVERGENCE=1
RUN_PERFORMANCE=1

# ==========================================================
# Solver executables
# ==========================================================

SER_JACOBI="./ser_jacobi"
PAR_JACOBI="./par_jacobi"
PAR_JPCG="./par_jpcg"

# ==========================================================
# Output configuration
# ==========================================================

RESULTS_DIR="results_cluster"
RAW_DIR="${RESULTS_DIR}/raw"

# ==========================================================
# Jacobi convergence study
# ==========================================================

JACOBI_GRIDS=(8 16 32 64 128 256)
JACOBI_DIGITS=(2 4 6 8)

# ==========================================================
# JPCG convergence study
# ==========================================================

JPCG_GRIDS=(8 16 32 64 128 256 512)
JPCG_DIGITS=(2 4 6 8)
JPCG_RANKS=1
# ==========================================================
# Parallel validation study
# ==========================================================

VALIDATION_GRIDS=(64 128)
VALIDATION_RANKS=(1 2 4 8 16)
VALIDATION_DIGITS=6

# ==========================================================
# Spatial convergence study
# ==========================================================

SPATIAL_GRIDS=(8 16 32 64 128 256 512)
SPATIAL_DIGITS=10
SPATIAL_RANKS=1

# ==========================================================
# Performance study
# ==========================================================

PERFORMANCE_GRIDS=(32 64 128 256 512 1024 2048)
PERFORMANCE_RANKS=(1 2 4 8)

JACOBI_ITERATIONS=1000
JPCG_ITERATIONS=100

PERFORMANCE_DIGITS=6
PERFORMANCE_REPETITIONS=5

# ==========================================================
# MPI configuration
# ==========================================================

MPI_LAUNCHER=(mpiexec --map-by node --bind-to core)
MPI_RANK_FLAG="-n"