#!/usr/bin/env bash
# Builds the ISO from ANY Linux (or WSL2 on Windows) that has Docker installed.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
docker run --rm -it --privileged \
    -v "$PWD":/ocean -w /ocean \
    archlinux:latest bash ./build.sh
