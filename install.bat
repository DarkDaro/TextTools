@echo off
rem TextTools - установщик v1 (30.11): проверяет Python, ставит
rem зависимости, гоняет doctor и предлагает открыть окно. Одноразовая
rem настройка; дальше программа запускается через textools_gui.bat.
setlocal EnableExtensions EnableDelayedExpansion
chcp 65001 >nul
cd /d "%~dp0"
title TextTools - установка

echo.
echo  ============================================
echo   TextTools - установка
echo  ============================================
echo.
echo   Папка программы: %CD%
echo.

if not exist "textools.py" (
    echo  ЭТО НЕ ПАПКА ПРОГРАММЫ: textools.py не найден.
    echo  Распакуй архив целиком и запусти install.bat внутри папки.
    pause
    exit /b 1
)

set "PYEXE="
where python >nul 2>nul && set "PYEXE=python"
if not defined PYEXE where py >nul 2>nul && set "PYEXE=py"
if defined PYEXE goto havepy

echo  [1/5] Python не найден - пробую поставить через winget...
where winget >nul 2>nul || goto nopy
winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
where python >nul 2>nul && set "PYEXE=python"
if not defined PYEXE where py >nul 2>nul && set "PYEXE=py"
if defined PYEXE goto havepy

:nopy
echo.
echo   Python не появился в PATH. Скачай его с https://www.python.org/downloads/
echo   (при установке отметь галочку "Add python.exe to PATH"),
echo   открой новое окно и запусти install.bat снова.
echo.
pause
exit /b 1

:havepy
set "PYVER="
for /f %%v in ('%PYEXE% -c "import sys; print(sys.version_info.major*100+sys.version_info.minor)"') do set "PYVER=%%v"
if not defined PYVER goto nopy
echo  [1/5] Python найден, версия !PYVER!.
if !PYVER! LSS 310 goto oldpy
goto deps

:oldpy
echo        СЛИШКОМ СТАРАЯ версия: нужен Python 3.10 или новее.
echo        Обнови с https://www.python.org/downloads/ и запусти снова.
echo.
pause
exit /b 1

:deps
echo  [2/5] Ставлю зависимости из requirements.txt...
%PYEXE% -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto pifail

echo  [3/5] Проверяю импорты: customtkinter, pymorphy3, yaml, docx...
%PYEXE% -c "import customtkinter, pymorphy3, yaml, docx; print('imports: OK')"
if errorlevel 1 goto impfail

echo  [4/5] Проверка целостности (doctor, без сети)...
%PYEXE% textools.py doctor
if errorlevel 1 goto docfail

echo  [5/5] Установка завершена.
echo.
set "ANS="
set /p "ANS=Запустить окно TextTools сейчас? [Y/n] "
if /i "!ANS!"=="n" goto done
start "" "%~dp0textools_gui.bat"

:done
echo.
echo  Дальше программа запускается двойным кликом: textools_gui.bat.
echo.
pause
exit /b 0

:pifail
echo.
echo   pip НЕ смог поставить зависимости. Частая причина - Python слишком
echo   новый для части пакетов. Пришли весь текст из этого окна тому,
echo   кто дал тебе эту папку.
echo.
pause
exit /b 1

:impfail
echo.
echo   Часть зависимостей не импортируется - смотри текст ошибки выше.
echo.
pause
exit /b 1

:docfail
echo.
echo   doctor нашёл проблемы в папке - текст выше скажет, чего не хватает.
echo.
pause
exit /b 1
