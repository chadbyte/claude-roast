#!/bin/bash
# ClaudeRoast Installer
# https://github.com/chadbyte/claude-roast

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
BOLD='\033[1m'
DIM='\033[2m'
NC='\033[0m' # No Color

INSTALL_DIR="${HOME}/.claude/plugins/claude-roast"
ALIAS_LINE="alias claude='claude --plugin-dir ~/.claude/plugins/claude-roast'"

# Spinner function
spin() {
    local pid=$1
    local delay=0.1
    local frames='⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏'
    while kill -0 "$pid" 2>/dev/null; do
        for (( i=0; i<${#frames}; i++ )); do
            printf "\r  ${CYAN}%s${NC} %s" "${frames:$i:1}" "$2"
            sleep $delay
        done
    done
    printf "\r"
}

# Step indicator
step() {
    printf "  ${GREEN}✓${NC} %s\n" "$1"
}

step_info() {
    printf "  ${BLUE}→${NC} %s\n" "$1"
}

# Banner
clear
echo ""
printf "${MAGENTA}${BOLD}"
cat << 'EOF'
   _____ _                 _      _____                 _
  / ____| |               | |    |  __ \               | |
 | |    | | __ _ _   _  __| | ___| |__) |___   __ _ ___| |_
 | |    | |/ _` | | | |/ _` |/ _ \  _  // _ \ / _` / __| __|
 | |____| | (_| | |_| | (_| |  __/ | \ \ (_) | (_| \__ \ |_
  \_____|_|\__,_|\__,_|\__,_|\___|_|  \_\___/ \__,_|___/\__|
EOF
printf "${NC}"
echo ""
printf "  ${DIM}Don't let AI rot your brain${NC}\n"
echo ""
printf "  ${DIM}────────────────────────────────────────────${NC}\n"
echo ""

# Remove existing installation
if [ -d "$INSTALL_DIR" ]; then
    step "Removing previous installation"
    rm -rf "$INSTALL_DIR"
fi

# Create plugins directory
mkdir -p "${HOME}/.claude/plugins"

# Clone repository with spinner
printf "  ${CYAN}⠋${NC} Downloading ClaudeRoast..."
(git clone --depth 1 --quiet https://github.com/chadbyte/claude-roast.git "$INSTALL_DIR" 2>/dev/null) &
spin $! "Downloading ClaudeRoast..."
step "Downloaded ClaudeRoast"

# Clean up
rm -rf "${INSTALL_DIR}/.git"
step "Cleaned up temporary files"

# Detect shell config file
if [ -n "$ZSH_VERSION" ] || [ -f "${HOME}/.zshrc" ]; then
    SHELL_RC="${HOME}/.zshrc"
    SHELL_NAME="zsh"
elif [ -f "${HOME}/.bashrc" ]; then
    SHELL_RC="${HOME}/.bashrc"
    SHELL_NAME="bash"
else
    SHELL_RC=""
    SHELL_NAME=""
fi

# Add alias
if [ -n "$SHELL_RC" ]; then
    if ! grep -q "claude-roast" "$SHELL_RC" 2>/dev/null; then
        echo "" >> "$SHELL_RC"
        echo "# ClaudeRoast plugin" >> "$SHELL_RC"
        echo "$ALIAS_LINE" >> "$SHELL_RC"
        step "Added alias to ${SHELL_NAME} config"
    else
        step "Alias already configured"
    fi
fi

# Success
echo ""
printf "  ${DIM}────────────────────────────────────────────${NC}\n"
echo ""
printf "  ${GREEN}${BOLD}Installation complete!${NC}\n"
echo ""
printf "  ${YELLOW}Next steps:${NC}\n"
echo ""
printf "    ${BOLD}1.${NC} Open a new terminal\n"
printf "    ${BOLD}2.${NC} Run ${CYAN}claude${NC}\n"
printf "    ${BOLD}3.${NC} Run ${CYAN}/claude-roast:setup-global${NC}\n"
echo ""
printf "  ${DIM}Start thinking. Stop outsourcing.${NC} 🧠\n"
echo ""
