@echo off
echo Instalando dependencias do Dashboard FLIP SAC...
echo.

REM Ativar ambiente virtual se existir
if exist .venv\Scripts\activate.bat (
    echo Ativando ambiente virtual...
    call .venv\Scripts\activate.bat
)

REM Tentar com python -m pip primeiro (mais confiavel no Windows)
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo.
    echo Erro na instalacao. Tentando instalar pacotes individualmente...
    python -m pip install streamlit pandas plotly
)

echo.
echo Instalacao concluida!
echo.
echo Para executar o dashboard, use:
echo run_dashboard.bat
echo ou
echo streamlit run dashboard.py
pause

