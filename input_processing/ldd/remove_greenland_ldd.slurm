#!/usr/bin/env bash
#SBATCH --job-name=remove_greenland_ldd
#SBATCH --partition=defq
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=24G
#SBATCH --time=00:30:00
#SBATCH --output=%x_%j.log

# Write the LDDs without Greenland to catalogue/preprocess_output/ldd.
# Submit from this folder: sbatch remove_greenland_ldd.slurm
set -euo pipefail

export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
pixi run python -u remove_greenland_ldd.py
