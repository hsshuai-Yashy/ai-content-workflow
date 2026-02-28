#!/bin/bash

echo "========================================"
echo "  AI Content Workflow - Frontend Build"
echo "  with i18n Support"
echo "========================================"
echo ""

echo "[1/4] Cleaning old build files..."
cd src/web/frontend
if [ -d "dist" ]; then
    rm -rf dist
    echo "Old dist folder removed."
else
    echo "No old dist folder found."
fi
echo ""

echo "[2/4] Installing vue-i18n dependency..."
npm install vue-i18n@^9.8.0
if [ $? -ne 0 ]; then
    echo "Error: npm install failed!"
    cd ../../..
    exit 1
fi
echo ""

echo "[3/4] Building frontend..."
npm run build
if [ $? -ne 0 ]; then
    echo "Error: Build failed!"
    cd ../../..
    exit 1
fi
echo ""

echo "[4/4] Verifying build..."
if [ -d "dist" ]; then
    echo "Build successful! dist folder created."
else
    echo "Warning: dist folder not found after build."
fi

cd ../../..
echo ""
echo "========================================"
echo "  Build Complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo "  1. Start server: python -m src.web.server"
echo "  2. Visit: http://localhost:8000/"
echo "  3. Click language button in top-right corner"
echo ""
