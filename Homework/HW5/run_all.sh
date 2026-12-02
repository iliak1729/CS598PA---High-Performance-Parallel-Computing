#!/bin/bash

set -e
set -o pipefail

# ==========================================================
# Set project directory
# ==========================================================

cd "$(dirname "${BASH_SOURCE[0]}")"

# ==========================================================
# Select configuration file
# ==========================================================

CONFIG_FILE="${1:-scripts/config_local.sh}"

if [[ ! -f "$CONFIG_FILE" ]]; then
    echo "ERROR: Configuration file not found: $CONFIG_FILE"
    exit 1
fi

# Convert to absolute path and export to child scripts
export CONFIG_FILE="$(realpath "$CONFIG_FILE")"

source "$CONFIG_FILE"

echo "=========================================="
echo "          EXPERIMENT CONFIGURATION"
echo "=========================================="
echo "Configuration: $CONFIG_FILE"
echo "Results:       $RESULTS_DIR"
echo "=========================================="

# ==========================================================
# Compile all solvers
# ==========================================================

echo "=========================================="
echo "           COMPILING SOLVERS"
echo "=========================================="

make

# ==========================================================
# Run selected experiments
# ==========================================================

if (( RUN_JACOBI_CONVERGENCE )); then
    bash scripts/run_jacobi_convergence.sh
fi

if (( RUN_JPCG_CONVERGENCE )); then
    bash scripts/run_jpcg_convergence.sh
fi

if (( RUN_PARALLEL_VALIDATION )); then
    bash scripts/run_parallel_validation.sh
fi

if (( RUN_SPATIAL_CONVERGENCE )); then
    bash scripts/run_spatial_convergence.sh
fi

if (( RUN_PERFORMANCE )); then
    bash scripts/run_performance.sh
fi

# ==========================================================
# Completion message
# ==========================================================

echo "=========================================="
echo "     ALL SELECTED EXPERIMENTS COMPLETE"
echo "=========================================="
echo "Configuration: $CONFIG_FILE"
echo "Results:       $RESULTS_DIR"
echo "=========================================="