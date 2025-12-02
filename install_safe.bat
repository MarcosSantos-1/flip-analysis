@echo off
echo Instalando dependencias do Dashboard FLIP SAC (modo seguro)...
echo Este script instala apenas pacotes com wheels pre-compilados (sem necessidade de compilador)
echo.

REM Ativar ambiente virtual se existir
if exist .venv\Scripts\activate.bat (
    echo Ativando ambiente virtual...
    call .venv\Scripts\activate.bat
)

REM Atualizar pip primeiro
python -m pip install --upgrade pip

REM Instalar apenas wheels pre-compilados (--only-binary :all: força isso)
echo.
echo Instalando streamlit...
python -m pip install --only-binary :all: streamlit

echo.
echo Instalando pandas (versao com wheel pre-compilado)...
python -m pip install --only-binary :all: "pandas>=2.2.0"

echo.
echo Instalando plotly...
python -m pip install --only-binary :all: plotly

echo.
echo.
echo Instalacao concluida!
echo.
echo Para executar o dashboard, use:
echo run_dashboard.bat
pause

