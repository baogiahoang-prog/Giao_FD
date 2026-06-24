@echo off
chcp 65001 >nul
title Failed Delivery Tool
cd /d "%~dp0"

echo ===================================================
echo   FAILED DELIVERY TOOL
echo ===================================================
echo.

REM ----- Buoc 1: Tu tim Python tren may (khong dung duong dan cung) -----
echo [1/3] Dang tim Python tren may...

set "PY="

REM Thu dung "py launcher" truoc (chuan, di kem moi ban Python tu python.org)
py -3 --version >nul 2>&1
if not errorlevel 1 (
    set "PY=py -3"
    goto :found
)

REM Thu dung "python" trong PATH
python --version >nul 2>&1
if not errorlevel 1 (
    set "PY=python"
    goto :found
)

REM Khong tim thay Python nao ca
echo.
echo [LOI] Khong tim thay Python tren may nay.
echo Vui long cai Python tai: https://www.python.org/downloads/
echo Khi cai, nho TICK chon "Add Python to PATH".
echo.
pause
exit /b 1

:found
echo Da tim thay Python: %PY%
echo.

REM ----- Buoc 2: Kiem tra thu vien can thiet, neu thieu thi tu cai -----
echo [2/3] Dang kiem tra thu vien can thiet...
%PY% -c "import gspread, oauth2client, pygame, pandas, openpyxl" >nul 2>&1
if errorlevel 1 (
    echo Mot so thu vien con thieu, dang cai dat ^(chi can cai 1 lan, hoi lau^)...
    %PY% -m pip install --upgrade pip >nul 2>&1
    %PY% -m pip install gspread oauth2client pygame pandas openpyxl
    if errorlevel 1 (
        echo.
        echo [LOI] Cai thu vien khong thanh cong. Kiem tra lai ket noi mang.
        echo.
        pause
        exit /b 1
    )
) else (
    echo Da co day du thu vien can thiet.
)
echo.

REM ----- Buoc 3: Chay tool -----
echo [3/3] Dang khoi chay tool...
echo.
%PY% delivery_tracker.py

if errorlevel 1 (
    echo.
    echo [LOI] Tool gap loi khi chay. Xem chi tiet loi phia tren.
    echo.
)

pause
