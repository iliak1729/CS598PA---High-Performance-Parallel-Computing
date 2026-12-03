#!/bin/bash

set -e
set -o pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"

# ============================================================
# Load environment
# ============================================================

module load openmpi

# ============================================================
# Create directories
# ============================================================

mkdir -p logs

# ============================================================
# Compile solver
# ============================================================

echo "Compiling solver..."

make clean
make -j 4

if [[ ! -x ./bin/parallel_3D ]]; then
    echo "[ERROR] Solver executable was not created."
    exit 1
fi
# ============================================================
# Submit campaigns
# ============================================================

echo "Submitting validation campaign..."
sbatch slurm/validation.slurm

echo "Submitting spatial convergence campaign..."
sbatch slurm/spatial_convergence.slurm

echo "Submitting decomposition campaign..."
sbatch slurm/decomposition.slurm

echo "Submitting weak scaling campaign..."
sbatch slurm/weak_scaling.slurm

echo "Submitting performance campaign..."
sbatch slurm/performance.slurm

# ============================================================
# Display submitted jobs
# ============================================================

echo
echo "All campaigns submitted."
echo

squeue -u "$USER"