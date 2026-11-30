@echo off
rem TextTools - ярлыки одним кликом (30.11): создаёт или обновляет
rem ярлыки на рабочем столе (запуск и обновление), убирает чужие и
rem сломанные ярлыки TextTools, фиксирует каноническую папку.
rem Работу делает tools/make_shortcuts.ps1; батник - вход двойным
rem кликом, чтобы PowerShell руками открывать не пришлось. Тот же шаг
rem уже входит в update.bat [3/6]; отдельно - когда обновляться не
rem надо, а ярлыки поправить хочется.
setlocal
chcp 65001 >nul
cd /d "%~dp0"
title TextTools - ярлыки

if not exist "textools_gui.bat" (
    echo  ЭТО НЕ ПАПКА ПРОГРАММЫ: textools_gui.bat не найден.
    echo  Ярлыки не создаю - запусти батник из папки TextTools.
    pause
    exit /b 1
)

echo.
echo  Создаю и обновляю ярлыки на рабочем столе...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\make_shortcuts.ps1"
if errorlevel 1 (
    echo.
    echo  ЯРЛЫКИ НЕ СОЗДАНЫ - смотри причину выше.
    pause
    exit /b 1
)
echo  Готово: ярлыки на рабочем столе свежие.
timeout /t 2 /nobreak >nul
exit /b 0
