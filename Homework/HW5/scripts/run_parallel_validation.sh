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

csv_file="${RESULTS_DIR}/parallel_validation.csv"

init_csv "$csv_file"

# ==========================================================
# Parallel validation study
# ==========================================================

echo "=========================================="
echo "       PARALLEL VALIDATION STUDY"
echo "=========================================="

for solver in par_jacobi par_jpcg; do

    echo "------------------------------------------"
    echo "Solver: $solver"
    echo "------------------------------------------"

    for N in "${VALIDATION_GRIDS[@]}"; do

        for P in "${VALIDATION_RANKS[@]}"; do

            run_case "$csv_file" "$solver" "$N" "$P" \
                "$VALIDATION_DIGITS" 0 1

        done

    done

done

# ==========================================================
# Completion message
# ==========================================================

echo "=========================================="
echo "PARALLEL VALIDATION STUDY COMPLETE"
echo "Results: $csv_file"
echo "=========================================="