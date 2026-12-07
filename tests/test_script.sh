#!/bin/bash
# Демонстрационные сценарии работы Predict Diagnosis.
# Запускать из корня проекта: ./tests/test_script.sh

if command -v python3 >/dev/null 2>&1; then
    PYTHON=python3
else
    PYTHON=python
fi

echo "1. Справка по командам"
$PYTHON bin/predict_diagnosis --help

echo ""
echo "2. Анализ выборки по умолчанию (data/patients.json)"
$PYTHON bin/predict_diagnosis

echo ""
echo "3. Анализ тестовой выборки (tests/data.json)"
$PYTHON bin/predict_diagnosis tests/data.json

echo ""
echo "4. Демонстрация валидации (tests/invalid_patients.json)"
$PYTHON bin/predict_diagnosis tests/invalid_patients.json

echo ""
echo "5. Отчёт и графики (output/)"
$PYTHON bin/predict_diagnosis tests/data.json --report output/report.txt --plots output/plots

echo ""
echo "6. Unit-тесты (unittest)"
$PYTHON -m unittest discover -s tests -v

echo ""
echo "Все сценарии выполнены!"
