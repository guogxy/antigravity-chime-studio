#!/usr/bin/env bash
set -euo pipefail

REPO_URL="${CHIME_STUDIO_REPO:-https://github.com/guogxy/antigravity-chime-studio.git}"
PLUGIN_DIR="${HOME}/.gemini/config/plugins/chime-studio"
SCRIPT_DIR=""

if [ -n "${BASH_SOURCE[0]:-}" ] && [ -f "${BASH_SOURCE[0]}" ]; then
  SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
fi

echo "==> Installing Chime Studio plugin to: ${PLUGIN_DIR}"
mkdir -p "$(dirname "${PLUGIN_DIR}")"

if [ -n "${SCRIPT_DIR}" ] && [ -f "${SCRIPT_DIR}/plugin.json" ] && [ -d "${SCRIPT_DIR}/assets/sounds" ]; then
  # Local clone install
  rm -rf "${PLUGIN_DIR}"
  mkdir -p "${PLUGIN_DIR}"
  cp -R "${SCRIPT_DIR}/plugin.json" \
        "${SCRIPT_DIR}/hooks.json" \
        "${SCRIPT_DIR}/README.md" \
        "${SCRIPT_DIR}/LICENSE" \
        "${SCRIPT_DIR}/assets" \
        "${SCRIPT_DIR}/scripts" \
        "${SCRIPT_DIR}/skills" \
        "${PLUGIN_DIR}/"
else
  # Remote curl | bash install
  TMP_DIR="$(mktemp -d)"
  trap 'rm -rf "${TMP_DIR}"' EXIT
  git clone --depth 1 "${REPO_URL}" "${TMP_DIR}/repo"
  rm -rf "${PLUGIN_DIR}"
  mkdir -p "${PLUGIN_DIR}"
  cp -R "${TMP_DIR}/repo/plugin.json" \
        "${TMP_DIR}/repo/hooks.json" \
        "${TMP_DIR}/repo/README.md" \
        "${TMP_DIR}/repo/LICENSE" \
        "${TMP_DIR}/repo/assets" \
        "${TMP_DIR}/repo/scripts" \
        "${TMP_DIR}/repo/skills" \
        "${PLUGIN_DIR}/"
fi

chmod +x "${PLUGIN_DIR}/scripts/chime.py" \
         "${PLUGIN_DIR}/scripts/hook_runner.py" \
         "${PLUGIN_DIR}/scripts/generate_sounds.py"

echo ""
echo "✓ Chime Studio installed successfully!"
echo "  Manage sounds via chat:  /chime-studio"
echo "  Manage sounds via CLI:   python3 \"${PLUGIN_DIR}/scripts/chime.py\" status"

if [ -f "${HOME}/.gemini/config/hooks.json" ]; then
  echo ""
  echo "! Notice: Detected existing ${HOME}/.gemini/config/hooks.json."
  echo "  If it also contains notification sound hooks, remove them to avoid double chimes."
fi
