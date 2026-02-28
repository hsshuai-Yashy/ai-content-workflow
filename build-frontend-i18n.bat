@echo off
echo ========================================
echo   AI Content Workflow - Frontend Build
echo   with i18n Support
echo ========================================
echo.

echo [1/4] Cleaning old build files...
cd src\web\frontend
if exist dist (
    rmdir /s /q dist
    echo Old dist folder removed.
) else (
    echo No old dist folder found.
)
echo.

echo [2/4] Installing vue-i18n dependency...
call npm install vue-i18n@^9.8.0
if errorlevel 1 (
    echo Error: npm install failed!
    cd ..\..\..
    pause
    exit /b 1
)
echo.

echo [3/4] Building frontend...
call npm run build
if errorlevel 1 (
    echo Error: Build failed!
    cd ..\..\..
    pause
    exit /b 1
)
echo.

echo [4/4] Verifying build...
if exist dist (
    echo Build successful! dist folder created.
) else (
    echo Warning: dist folder not found after build.
)

cd ..\..\..
echo.
echo ========================================
echo   Build Complete!
echo ========================================
echo.
echo Next steps:
echo   1. Start server: python -m src.web.server
echo   2. Visit: http://localhost:8000/
echo   3. Click language button in top-right corner
echo.
pause
