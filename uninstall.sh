#!/usr/bin/env bash
set -euo pipefail

PLUGIN_DIR="${HOME}/.gemini/config/plugins/chime-studio"
DATA_DIR="${HOME}/.gemini/antigravity/plugin_data/chime-studio"
PURGE=false

if [ "${1:-}" = "--purge" ]; then
  PURGE=true
fi

if [ -d "${PLUGIN_DIR}" ]; then
  rm -rf "${PLUGIN_DIR}"
  echo "✓ Removed plugin directory: ${PLUGIN_DIR}"
else
  echo "Plugin directory not found: ${PLUGIN_DIR}"
fi

if [ "${PURGE}" = true ]; then
  if [ -d "${DATA_DIR}" ]; then
    rm -rf "${DATA_DIR}"
    echo "✓ Purged user config and custom sounds: ${DATA_DIR}"
  fi
else
  echo "  (Preserved your config & custom sounds in ${DATA_DIR}. Pass --purge to delete them.)"
fi
