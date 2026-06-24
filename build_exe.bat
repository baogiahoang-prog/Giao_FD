@echo off
chcp 65001 >nul
title Build FailedDelivery.exe
cd /d "%~dp0"

echo ===================================================
echo   BUILD FailedDelivery.exe
echo ===================================================
echo.

REM ----- Buoc 0: Tu tim Python tren may (khong dung duong dan cung) -----
echo [0/4] Dang tim Python tren may...

set "PY="

py -3 --version >nul 2>&1
if not errorlevel 1 (
    set "PY=py -3"
    goto :found
)

python --version >nul 2>&1
if not errorlevel 1 (
    set "PY=python"
    goto :found
)

echo.
echo [LOI] Khong tim thay Python tren may nay.
echo Vui long cai Python tai: https://www.python.org/downloads/
echo Khi cai, nho TICK chon "Add Python to PATH".
echo.
pause
exit /b 1

:found
echo Da tim thay Python: %PY%
%PY% --version
echo.

REM ----- Buoc 1: Kiem tra pip co san chua, neu chua co thi tu cai -----
echo [1/4] Dang kiem tra pip...
%PY% -m pip --version >nul 2>&1
if errorlevel 1 (
    echo Chua co pip, dang cai dat...
    %PY% -m ensurepip --upgrade
)

REM ----- Buoc 2: Cai cac thu vien can thiet (bo qua neu da co) -----
echo [2/4] Dang cai dat cac thu vien can thiet...
%PY% -m pip install --upgrade pyinstaller gspread oauth2client pygame pandas openpyxl
if errorlevel 1 (
    echo.
    echo [LOI] Cai thu vien khong thanh cong. Kiem tra lai ket noi mang.
    echo.
    pause
    exit /b 1
)

echo.
echo [3/4] Dang build file .exe (co the mat 1-2 phut)...
echo.

REM ----- Buoc 3: Build file .exe -----
%PY% -m PyInstaller --onefile --noconsole --name "FailedDelivery" ^
  --add-data "co.mp3;." ^
  --add-data "khong.mp3;." ^
  --add-data "trung.mp3;." ^
  --add-data "credentials.json.json;." ^
  delivery_tracker.py

if errorlevel 1 (
    echo.
    echo [LOI] Build khong thanh cong. Xem chi tiet loi phia tren.
    echo.
    pause
    exit /b 1
)

echo.
echo [4/4] Hoan tat!
echo.
echo File exe nam tai: dist\FailedDelivery.exe
echo Ban chi can copy file nay sang may khac la chay duoc,
echo khong can copy mp3 hay credentials rieng nua.
echo.
pause
