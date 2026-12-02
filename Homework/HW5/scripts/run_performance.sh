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

csv_file="${RESULTS_DIR}/parallel_performance.csv"

init_csv "$csv_file"

# ==========================================================
# Performance study
# ==========================================================

echo "=========================================="
echo "        PARALLEL PERFORMANCE STUDY"
echo "=========================================="

for solver in par_jacobi par_jpcg; do

    # Determine fixed iteration count
    case "$solver" in

        par_jacobi)
            iterations="$JACOBI_ITERATIONS"
            ;;

        par_jpcg)
            iterations="$JPCG_ITERATIONS"
            ;;

    esac

    echo "------------------------------------------"
    echo "Solver: $solver"
    echo "Fixed iterations: $iterations"
    echo "------------------------------------------"

    for N in "${PERFORMANCE_GRIDS[@]}"; do

        for P in "${PERFORMANCE_RANKS[@]}"; do

            for ((rep = 1; rep <= PERFORMANCE_REPETITIONS; rep++)); do

                run_case "$csv_file" "$solver" "$N" "$P" \
                    "$PERFORMANCE_DIGITS" "$iterations" "$rep"

            done

        done

    done

done

# ==========================================================
# Completion message
# ==========================================================

echo "=========================================="
echo "PARALLEL PERFORMANCE STUDY COMPLETE"
echo "Results: $csv_file"
echo "=========================================="