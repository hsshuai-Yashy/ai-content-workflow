@echo off
echo ========================================
echo   Quick Frontend Rebuild
echo ========================================
echo.

cd src\web\frontend

echo [1/2] Building frontend...
call npm run build
if errorlevel 1 (
    echo Error: Build failed!
    cd ..\..\..
    pause
    exit /b 1
)
echo.

echo [2/2] Verifying build...
if exist dist (
    echo Build successful! dist folder updated.
    echo.
    echo Latest build timestamp:
    dir dist /od | find "/"
) else (
    echo Warning: dist folder not found after build.
)

cd ..\..\..
echo.
echo ========================================
echo   Rebuild Complete!
echo ========================================
echo.
echo Next steps:
echo   1. Restart server: python -m src.web.server
echo   2. Clear browser cache (Ctrl+Shift+Delete)
echo   3. Test generate-content API (should timeout after 5 minutes, not 30 seconds)
echo.
pause
