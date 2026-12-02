#!/usr/bin/env bash
set -euo pipefail
export NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
# shellcheck disable=SC1091
. "$NVM_DIR/nvm.sh"
nvm use 22 >/dev/null
cd "$(dirname "$0")/../apps/mobile"
export REACT_NATIVE_PACKAGER_HOSTNAME="${REACT_NATIVE_PACKAGER_HOSTNAME:-192.168.169.12}"
echo "Expo Go: exp://${REACT_NATIVE_PACKAGER_HOSTNAME}:8081"
exec npx expo start --lan --port 8081
