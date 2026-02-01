#!/bin/bash
# CodeCheck Setup Script
# Run this script to set up the development environment

set -e

echo "=========================================="
echo "  CodeCheck Development Setup"
echo "=========================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get the script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT"

echo -e "\n${YELLOW}Step 1: Setting up environment files...${NC}"

# Create .env if it doesn't exist
if [ ! -f .env ]; then
    cat > .env << 'EOF'
# CodeCheck Environment Variables - Local Development

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000

# Backend
DEBUG=true
HOST=0.0.0.0
PORT=8000
EOF
    echo -e "${GREEN}Created .env file${NC}"
else
    echo -e "${GREEN}.env file already exists${NC}"
fi

# Create backend/.env if it doesn't exist
if [ ! -f backend/.env ]; then
    cat > backend/.env << 'EOF'
# CodeCheck Backend Environment Variables - Local Development

DEBUG=true
HOST=0.0.0.0
PORT=8000
EOF
    echo -e "${GREEN}Created backend/.env file${NC}"
else
    echo -e "${GREEN}backend/.env file already exists${NC}"
fi

echo -e "\n${YELLOW}Step 2: Installing frontend dependencies...${NC}"
npm install

echo -e "\n${YELLOW}Step 3: Installing backend dependencies...${NC}"
if command -v python3 &> /dev/null; then
    PYTHON=python3
elif command -v python &> /dev/null; then
    PYTHON=python
else
    echo -e "${RED}Python not found. Please install Python 3.11+${NC}"
    exit 1
fi

cd backend
$PYTHON -m pip install -r requirements.txt
cd ..

echo -e "\n${YELLOW}Step 4: Verifying installation...${NC}"

# Test frontend build
echo "Testing frontend build..."
npm run build > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}Frontend build: OK${NC}"
else
    echo -e "${RED}Frontend build: FAILED${NC}"
    exit 1
fi

# Test backend imports
echo "Testing backend imports..."
cd backend
$PYTHON -c "from main import app; print('Backend imports: OK')" 2>/dev/null
if [ $? -ne 0 ]; then
    echo -e "${RED}Backend imports: FAILED${NC}"
    exit 1
fi
cd ..

echo -e "\n${GREEN}=========================================="
echo "  Setup Complete!"
echo "==========================================${NC}"
echo ""
echo "To start development:"
echo ""
echo "  Frontend (Terminal 1):"
echo "    npm run dev"
echo "    → Opens at http://localhost:3000"
echo ""
echo "  Backend (Terminal 2):"
echo "    cd backend && uvicorn main:app --reload"
echo "    → Opens at http://localhost:8000"
echo "    → API docs at http://localhost:8000/docs"
echo ""
