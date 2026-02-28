@echo off
echo ========================================
echo Quick Frontend Rebuild
echo ========================================
echo.

cd src\web\frontend

echo [1/3] Cleaning old build...
if exist dist rmdir /s /q dist

echo [2/3] Building frontend...
call npm run build

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: Build failed!
    echo Please check the error messages above.
    cd ..\..\..
    pause
    exit /b 1
)

echo [3/3] Build complete!
cd ..\..\..

echo.
echo ========================================
echo Frontend rebuilt successfully!
echo ========================================
echo.
echo Next steps:
echo 1. Clear browser cache (Ctrl+Shift+R)
echo 2. Restart server: python -m src.web.server
echo 3. Test the generate-content endpoint
echo.
pause
