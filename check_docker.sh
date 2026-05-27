#!/usr/bin/env bash
# Simple helper to check Docker/Colima availability and give install hints.

set -euo pipefail

echo "Checking Docker/Colima availability..."

if command -v docker >/dev/null 2>&1; then
  echo "docker: $(docker --version 2>/dev/null || echo 'version unknown')"
  if docker compose version >/dev/null 2>&1; then
    echo "docker compose is available"
  else
    echo "docker compose not found. Try: 'docker compose' (Docker CLI v2) or 'docker-compose'"
  fi
  exit 0
fi

if command -v colima >/dev/null 2>&1; then
  echo "docker CLI not found, but colima is installed. You can start colima to get a Docker daemon."
  echo "Start Colima with: colima start"
  echo "Check status: colima status"
  echo "After starting, verify: docker --version"
  exit 0
fi

echo "Neither 'docker' nor 'colima' found on this machine."
echo
echo "If you are on macOS Sonoma or newer, install Docker Desktop:" 
echo "  https://www.docker.com/get-started"
echo
echo "If Docker Desktop is unsupported on your macOS, install Colima + Docker CLI via Homebrew:" 
echo "  brew install colima docker"
echo "  colima start"
echo
echo "Or, if you prefer MacPorts (older macOS), see https://www.macports.org"

echo
echo "Usage: ./check_docker.sh [--start-colima]"
if [ "${1-}" = "--start-colima" ]; then
  if command -v colima >/dev/null 2>&1; then
    echo "Starting colima..."
    colima start
    echo "Colima started. Verify with: docker --version"
  else
    echo "colima not installed. Install with: brew install colima docker"
    exit 1
  fi
fi
