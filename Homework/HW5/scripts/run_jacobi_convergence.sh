#!/bin/bash

set -e
set -o pipefail

# ==========================================================
# Load common functions and configuration
# ==========================================================

source "$(dirname "${BASH_SOURCE[0]}")/common.sh"

# ==========================================================
# Initialize output file
# ==========================================================

csv_file="${RESULTS_DIR}/jacobi_convergence.csv"

init_csv "$csv_file"

# ==========================================================
# Jacobi convergence study
# ==========================================================

echo "=========================================="
echo "     SERIAL JACOBI CONVERGENCE STUDY"
echo "=========================================="

for N in "${JACOBI_GRIDS[@]}"; do

    for d in "${JACOBI_DIGITS[@]}"; do

        run_case "$csv_file" ser_jacobi "$N" 1 "$d" 0 1

    done

done

# ==========================================================
# Completion message
# ==========================================================

echo "=========================================="
echo "JACOBI CONVERGENCE STUDY COMPLETE"
echo "Results: $csv_file"
echo "=========================================="