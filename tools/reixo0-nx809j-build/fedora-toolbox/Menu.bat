@echo off
setlocal
chcp 936 >nul
where py.exe >nul 2>&1
if not errorlevel 1 (
  set "PY=py.exe -3"
) else (
  where python.exe >nul 2>&1
  if errorlevel 1 (
    echo Python 3 nao encontrado.
    pause
    exit /b 1
  )
  set "PY=python.exe"
)
:menu
cls
echo Fedora / Project Silicium - REDMAGIC 11 Pro NX809J
echo Metodo Super Fastboot documentado pelo projeto
echo.
echo 1. Conferir imagens e SHA256
echo 2. Inspecionar dispositivo Fastboot sem gravar
echo 3. Instalar somente Fedora se Silicium correto ja estiver instalado - APAGA OS DADOS
echo 4. Instalar boot e Fedora - APAGA OS DADOS
echo 0. Voltar ao Toolbox
echo.
set "sel="
set /p "sel=Opcao: "
if "%sel%"=="0" exit /b
if "%sel%"=="1" set "mode=check"
if "%sel%"=="2" set "mode=inspect"
if "%sel%"=="3" set "mode=userdata"
if "%sel%"=="4" set "mode=install"
if not "%sel%"=="1" if not "%sel%"=="2" if not "%sel%"=="3" if not "%sel%"=="4" goto menu
%PY% "%~dp0nx809j_fastboot.py" %mode%
echo.
pause
goto menu
