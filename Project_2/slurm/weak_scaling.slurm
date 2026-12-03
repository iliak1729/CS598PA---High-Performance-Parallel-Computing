#!/bin/bash
#SBATCH --account=26fa-cs598pa-eng
#SBATCH --partition=eng-instruction
#SBATCH --time=04:00:00
#SBATCH --nodes=2
#SBATCH --ntasks-per-node=64
#SBATCH --cpus-per-task=1
#SBATCH --job-name=WeakScaling
#SBATCH --exclusive
#SBATCH --output=logs/weak_scaling_%j.log

set -e
set -o pipefail

module load openmpi

cd "$SLURM_SUBMIT_DIR"

source scripts/config_cluster.sh
source scripts/common.sh
source scripts/run_weak_scaling.sh

initialize_results

run_weak_scaling

echo "Weak scaling campaign completed."