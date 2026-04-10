#!/bin/bash
# ==============================================================================
# Tactical Maze Capture — One-Click Launcher
# ==============================================================================
# This script handles everything: virtual environment setup, dependency
# installation, test validation, and launching the game.
# ==============================================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Colors for terminal output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m' # No Color

echo ""
echo -e "${CYAN}${BOLD}╔══════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}${BOLD}║       ⚔  Tactical Maze Capture  ⚔              ║${NC}"
echo -e "${CYAN}${BOLD}║       AI-Powered Grid Pursuit Game               ║${NC}"
echo -e "${CYAN}${BOLD}╚══════════════════════════════════════════════════╝${NC}"
echo ""

# --------------------------------------------------------------------------
# Step 1: Check Python
# --------------------------------------------------------------------------
echo -e "${YELLOW}[1/4]${NC} Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON=python3
elif command -v python &> /dev/null; then
    PYTHON=python
else
    echo -e "${RED}ERROR: Python is not installed. Please install Python 3.8+ and try again.${NC}"
    exit 1
fi

PY_VERSION=$($PYTHON --version 2>&1)
echo -e "  ${GREEN}✓${NC} Found $PY_VERSION"

# --------------------------------------------------------------------------
# Step 2: Set up virtual environment
# --------------------------------------------------------------------------
echo -e "${YELLOW}[2/4]${NC} Setting up virtual environment..."
if [ ! -d ".venv" ]; then
    echo -e "  Creating virtual environment..."
    $PYTHON -m venv .venv
    echo -e "  ${GREEN}✓${NC} Virtual environment created"
else
    echo -e "  ${GREEN}✓${NC} Virtual environment already exists"
fi

# Activate venv
source .venv/bin/activate

# --------------------------------------------------------------------------
# Step 3: Install dependencies
# --------------------------------------------------------------------------
echo -e "${YELLOW}[3/4]${NC} Installing dependencies..."
pip install -q -r requirements.txt 2>/dev/null
echo -e "  ${GREEN}✓${NC} All dependencies installed"

# --------------------------------------------------------------------------
# Step 4: Check .env configuration
# --------------------------------------------------------------------------
echo -e "${YELLOW}[4/4]${NC} Checking configuration..."
if [ -f ".env" ]; then
    # Check if GROQ_API_KEY is set (not empty/placeholder)
    GROQ_KEY=$(grep -oP 'GROQ_API_KEY=\K.*' .env 2>/dev/null || echo "")
    if [ -z "$GROQ_KEY" ] || [ "$GROQ_KEY" = "your_groq_api_key_here" ]; then
        echo -e "  ${YELLOW}⚠${NC}  GROQ_API_KEY not set in .env — AI explanations will use fallback mode"
        echo -e "      Get a free key at: ${CYAN}https://console.groq.com/keys${NC}"
    else
        echo -e "  ${GREEN}✓${NC} Groq API key detected"
    fi
else
    echo -e "  ${YELLOW}⚠${NC}  No .env file found — copying from .env.example"
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo -e "      Edit ${CYAN}.env${NC} and add your Groq API key for AI explanations"
    fi
fi

# --------------------------------------------------------------------------
# Run tests (quick validation)
# --------------------------------------------------------------------------
echo ""
echo -e "${CYAN}Running quick validation tests...${NC}"
if $PYTHON test_modules.py 2>&1; then
    echo ""
    echo -e "${GREEN}${BOLD}All modules validated successfully!${NC}"
else
    echo ""
    echo -e "${RED}${BOLD}Tests failed! Please check the error messages above.${NC}"
    exit 1
fi

# --------------------------------------------------------------------------
# Launch the game
# --------------------------------------------------------------------------
echo ""
echo -e "${CYAN}${BOLD}══════════════════════════════════════════════════${NC}"
echo -e "${GREEN}${BOLD}  Launching Tactical Maze Capture...${NC}"
echo -e "${CYAN}${BOLD}══════════════════════════════════════════════════${NC}"
echo ""
echo -e "  ${BOLD}Controls:${NC}"
echo -e "    • Click adjacent cells to move the Prey (red)"
echo -e "    • Use '🧱 Toggle Obstacle Mode' to place obstacles"
echo -e "    • Click '🤖 Explain Last Move' for AI analysis"
echo -e "    • Use the dropdown to compare algorithms"
echo ""

$PYTHON main.py
