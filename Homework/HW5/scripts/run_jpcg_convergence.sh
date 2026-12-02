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

csv_file="${RESULTS_DIR}/jpcg_convergence.csv"

init_csv "$csv_file"

# ==========================================================
# JPCG convergence study
# ==========================================================

echo "=========================================="
echo "         JPCG CONVERGENCE STUDY"
echo "=========================================="

for N in "${JPCG_GRIDS[@]}"; do

    for d in "${JPCG_DIGITS[@]}"; do

        run_case "$csv_file" par_jpcg "$N" "$JPCG_RANKS" "$d" 0 1

    done

done

# ==========================================================
# Completion message
# ==========================================================

echo "=========================================="
echo "JPCG CONVERGENCE STUDY COMPLETE"
echo "Results: $csv_file"
echo "=========================================="