#!/usr/bin/env bash
#SBATCH -J publish_catalogue
#SBATCH -p defq
#SBATCH -N 1
#SBATCH -n 1
#SBATCH -c 32
#SBATCH --mem=128G
#SBATCH -t 12:00:00
#SBATCH -o /scratch/depfg/RAWS/_logs/publish_%j_%u.log
# Build the shared catalogue from a fresh copy of main, never from local changes.
set -euo pipefail
umask 022   # only the owner of the stable catalogue can write to it
tmp=/scratch/depfg/RAWS/.build_$USER
rm -rf "$tmp"   # left behind if the last job was killed
trap 'rm -rf "$tmp"' EXIT
git clone --depth 1 --branch main https://github.com/UU-Hydro/RAWS.git "$tmp"
cd "$tmp/RAWS_data_catalogue"
ln -s /scratch/depfg/RAWS CATALOGUE
./create_catalogue.sh
git rev-parse HEAD > /scratch/depfg/RAWS/_logs/published_commit
