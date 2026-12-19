@echo off
setlocal
cd /d "%~dp0"
echo ============================================
echo   PROJECT SYNAPSE V2 - Research and LMS
echo ============================================
where py >nul 2>&1
if %ERRORLEVEL% EQU 0 (set PY=py) else (set PY=python)
if not exist ".venv\Scripts\python.exe" (
  echo Creating virtual environment...
  %PY% -m venv .venv
  if errorlevel 1 goto fail
)
set "PYEXE=.venv\Scripts\python.exe"
echo Checking dependencies...
"%PYEXE%" -c "import streamlit,fastapi,pandas,plotly" >nul 2>&1
if errorlevel 1 (
  "%PYEXE%" -m pip install --upgrade pip
  "%PYEXE%" -m pip install -r requirements.txt
  if errorlevel 1 goto fail
)
echo.
echo Select environment:
echo [1] Research Studio - interactive dashboard (port 8501)
echo [2] LMS - authenticated learner/tutor/admin app (port 8000)
echo [3] Create first LMS administrator
set /p MENU=Enter 1, 2 or 3: 
if "%MENU%"=="1" (
  "%PYEXE%" -m streamlit run app.py --server.address 127.0.0.1
  goto end
)
if "%MENU%"=="2" (
  "%PYEXE%" -m uvicorn lms.main:app --host 127.0.0.1 --port 8000
  goto end
)
if "%MENU%"=="3" (
  "%PYEXE%" scripts\create_admin.py
  goto end
)
echo Invalid selection.
goto end
:fail
echo ERROR. Ensure Python 3.11 or 3.12 is installed and available in PATH.
:end
pause
