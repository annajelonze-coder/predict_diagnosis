@echo off
chcp 65001 >nul
rem Демонстрационные сценарии. Запускать из корня проекта после py -m pip install .
cd /d "%~dp0"

echo 1. Проверка справки
predict_diagnosis --help
if errorlevel 1 exit /b 1

echo.
echo 2. Запуск стандартного файла patients.json
predict_diagnosis patients.json
if errorlevel 1 exit /b 1

echo.
echo 3. Проверка файла с некорректными записями
predict_diagnosis invalid_patients.json
if errorlevel 1 exit /b 1

echo.
echo 4. Формирование отчёта и графиков
predict_diagnosis patients.json --report output\report.txt --plots output\plots
if errorlevel 1 exit /b 1

echo.
echo 5. Запуск unit-тестов
python -m unittest discover -s . -v
if errorlevel 1 exit /b 1

echo Все сценарии выполнены успешно.
pause
