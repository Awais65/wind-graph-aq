#!/usr/bin/env bash
# Downloads the UCI Beijing Multi-Site Air-Quality dataset (CC BY 4.0) into data/raw/.
set -euo pipefail
cd "$(dirname "$0")/../data" 2>/dev/null || { mkdir -p "$(dirname "$0")/../data"; cd "$(dirname "$0")/../data"; }
mkdir -p raw && cd raw
curl -sSL -o beijing.zip "https://archive.ics.uci.edu/static/public/501/beijing+multi+site+air+quality+data.zip"
unzip -qo beijing.zip PRSA2017_Data_20130301-20170228.zip
unzip -qo PRSA2017_Data_20130301-20170228.zip
echo "Data in data/raw/PRSA_Data_20130301-20170228/"
