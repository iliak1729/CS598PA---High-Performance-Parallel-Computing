#!/bin/bash
#SBATCH --account=26fa-cs598pa-eng
#SBATCH --partition=eng-instruction
#SBATCH --time=04:00:00
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --exclusive
#SBATCH --job-name=Decomposition
#SBATCH --output=logs/decomposition_%j.log

set -e
set -o pipefail

module load openmpi

cd "$SLURM_SUBMIT_DIR"

source scripts/config_cluster.sh
source scripts/common.sh
source scripts/run_decomposition.sh

initialize_results

run_decomposition

echo "Decomposition campaign completed."