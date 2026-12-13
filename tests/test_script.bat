@echo off
chcp 65001 >nul
rem Демонстрационные сценарии. Запускать из корня проекта после py -m pip install .

echo 1. Проверка справки
predict_diagnosis --help
if errorlevel 1 exit /b 1

echo.
echo 2. Запуск стандартного файла tests/patients.json
predict_diagnosis
if errorlevel 1 exit /b 1

echo.
echo 3. Проверка файла с некорректными записями
predict_diagnosis tests\invalid_patients.json
if errorlevel 1 exit /b 1

echo.
echo 4. Формирование отчёта и графиков
predict_diagnosis tests\patients.json --report output\report.txt --plots output\plots
if errorlevel 1 exit /b 1

echo.
echo 5. Запуск unit-тестов
py -m unittest discover -s tests -v
if errorlevel 1 exit /b 1

echo Все сценарии выполнены успешно.
pause
