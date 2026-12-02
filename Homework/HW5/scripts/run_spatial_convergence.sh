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

csv_file="${RESULTS_DIR}/spatial_convergence.csv"

init_csv "$csv_file"

# ==========================================================
# Spatial convergence study
# ==========================================================

echo "=========================================="
echo "        SPATIAL CONVERGENCE STUDY"
echo "=========================================="

for N in "${SPATIAL_GRIDS[@]}"; do

    run_case "$csv_file" par_jpcg "$N" "$SPATIAL_RANKS" \
        "$SPATIAL_DIGITS" 0 1

done

# ==========================================================
# Completion message
# ==========================================================

echo "=========================================="
echo "SPATIAL CONVERGENCE STUDY COMPLETE"
echo "Results: $csv_file"
echo "=========================================="