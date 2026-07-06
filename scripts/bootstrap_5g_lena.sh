#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
NS3_DIR="$ROOT_DIR/external/ns-3-dev"
NS3_TAG="ns-3.48"
NS3_COMMIT="d2add90b452d600cfb4859baed8e9ea633519447"
NR_BRANCH="5g-lena-v5.0.y"
NR_COMMIT="47a3adc263f773556eaadac5a5341458dbc61c47"
JOBS="${JOBS:-1}"
BUILD_PROFILE="${BUILD_PROFILE:-default}"

for command in git g++ cmake python3; do
    command -v "$command" >/dev/null || {
        echo "Falta el comando requerido: $command" >&2
        exit 1
    }
done

mkdir -p "$ROOT_DIR/external"

if [[ ! -d "$NS3_DIR/.git" ]]; then
    git clone --depth 1 --branch "$NS3_TAG" \
        https://gitlab.com/nsnam/ns-3-dev.git "$NS3_DIR"
fi

if [[ ! -d "$NS3_DIR/contrib/nr/.git" ]]; then
    git clone --depth 1 --branch "$NR_BRANCH" \
        https://gitlab.com/cttc-lena/nr.git "$NS3_DIR/contrib/nr"
fi

git -C "$NS3_DIR" checkout --quiet "$NS3_COMMIT"
git -C "$NS3_DIR/contrib/nr" checkout --quiet "$NR_COMMIT"

python3 "$ROOT_DIR/scripts/prepare_scenario.py" --ns3-dir "$NS3_DIR"

cd "$NS3_DIR"
./ns3 configure -d "$BUILD_PROFILE" \
    --enable-modules=nr \
    --enable-examples \
    --disable-tests \
    --disable-python-bindings \
    --disable-werror \
    --disable-eigen

mkdir -p "$ROOT_DIR/results/smoke"
./ns3 run -j "$JOBS" \
    "scratch/urllc-embb-bwp --simTime=600ms --ueNumPergNb=2 --lambdaUll=500 --lambdaBe=500 --doubleOperationalBand=1 --centralFrequencyBand1=3475000000 --bandwidthBand1=50000000 --numerologyBwp1=2 --centralFrequencyBand2=3525000000 --bandwidthBand2=50000000 --numerologyBwp2=1 --outputDir=../../results/smoke --simTag=flows.txt"

echo "Prueba completada: $ROOT_DIR/results/smoke/flows.txt"
