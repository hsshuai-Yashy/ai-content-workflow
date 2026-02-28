@echo off
echo Cleaning frontend build files...
echo.

cd src\web\frontend

if exist dist (
    echo Removing dist folder...
    rmdir /s /q dist
    echo Done!
) else (
    echo No dist folder found.
)

if exist node_modules (
    echo.
    set /p clean_modules="Also remove node_modules? (y/N): "
    if /i "%clean_modules%"=="y" (
        echo Removing node_modules...
        rmdir /s /q node_modules
        echo Done!
    )
)

cd ..\..\..
echo.
echo Cleanup complete!
echo Run build-frontend-i18n.bat to rebuild.
pause
