@echo off
setlocal
chcp 936 >nul
where py.exe >nul 2>&1
if not errorlevel 1 (
  set "PY=py.exe -3"
) else (
  where python.exe >nul 2>&1
  if errorlevel 1 (
    echo Python 3 nao encontrado. Instale Python 3 e tente novamente.
    pause
    exit /b 1
  )
  set "PY=python.exe"
)
:menu
cls
echo Fedora / Project Silicium - REDMAGIC 11 Pro NX809J
echo Imagens experimentais. Nao houve teste de boot fisico.
echo.
echo 1. Conferir arquivos locais e SHA256
echo 2. Inspecionar EDL e GPT sem gravar particoes
echo 3. Instalar boot Silicium no slot confirmado
echo 4. Instalar Fedora em userdata - APAGA OS DADOS
echo 5. Restaurar backup de boot criado por este menu
echo 0. Voltar ao Toolbox
echo.
set "sel="
set /p "sel=Opcao: "
if "%sel%"=="0" exit /b
if "%sel%"=="1" set "mode=check"
if "%sel%"=="2" set "mode=inspect"
if "%sel%"=="3" set "mode=boot"
if "%sel%"=="4" set "mode=userdata"
if "%sel%"=="5" set "mode=restore"
if not "%sel%"=="1" if not "%sel%"=="2" if not "%sel%"=="3" if not "%sel%"=="4" if not "%sel%"=="5" goto menu
%PY% "%~dp0nx809j_edl.py" %mode%
echo.
pause
goto menu
