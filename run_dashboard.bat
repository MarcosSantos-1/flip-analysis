@echo off
echo Iniciando Dashboard FLIP SAC...
echo.

REM Ativar ambiente virtual se existir
if exist .venv\Scripts\activate.bat (
    echo Ativando ambiente virtual...
    call .venv\Scripts\activate.bat
)

REM Tentar executar com streamlit
streamlit run dashboard.py

if %errorlevel% neq 0 (
    echo.
    echo Tentando com python -m streamlit...
    python -m streamlit run dashboard.py
)

pause

