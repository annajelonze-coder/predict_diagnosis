@echo off
chcp 65001 >nul
rem Демонстрационные сценарии работы Predict Diagnosis.
rem Запускать из корня проекта: tests\test_script.bat

echo Тест 1: справка по командам
python bin\predict_diagnosis --help

echo.
echo Тест 2: анализ выборки по умолчанию (data/patients.json)
python bin\predict_diagnosis

echo.
echo Тест 3: анализ тестовой выборки (tests/data.json)
python bin\predict_diagnosis tests\data.json

echo.
echo Тест 4: демонстрация валидации (tests/invalid_patients.json)
python bin\predict_diagnosis tests\invalid_patients.json

echo.
echo Тест 5: отчёт и графики (output/)
python bin\predict_diagnosis tests\data.json --report output\report.txt --plots output\plots

echo.
echo Тест 6: unit-тесты (unittest)
python -m unittest discover -s tests -v

echo.
echo Все тесты завершены!
pause
