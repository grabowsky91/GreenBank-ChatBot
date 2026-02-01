@echo off
chcp 65001 >nul
echo ================================================
echo     GreenBank ChatBot - Установка
echo ================================================
echo.

REM Проверка Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python не найден!
    echo Установите Python 3.8+ с https://python.org
    pause
    exit /b 1
)

echo ✅ Python найден
echo.

REM Обновление pip
echo 📦 Обновление pip...
python -m pip install --upgrade pip --quiet

REM Установка зависимостей
echo 📚 Установка зависимостей...
pip install -r requirements.txt --quiet

if errorlevel 1 (
    echo ❌ Ошибка установки зависимостей
    pause
    exit /b 1
)

echo.
echo ================================================
echo ✅ Установка завершена успешно!
echo ================================================
echo.
echo 🚀 Запуск приложения...
echo.

REM Запуск приложения
python main.py

if errorlevel 1 (
    echo.
    echo ❌ Ошибка запуска приложения
    pause
    exit /b 1
)

pause