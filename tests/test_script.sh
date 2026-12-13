#!/bin/bash
# Демонстрационные сценарии. Запускать из корня проекта после pip install .
set -e

echo "1. Проверка справки"
predict_diagnosis --help

echo "2. Запуск стандартного файла tests/patients.json"
predict_diagnosis

echo "3. Проверка файла с некорректными записями"
predict_diagnosis tests/invalid_patients.json

echo "4. Формирование текстового отчёта и графиков"
predict_diagnosis tests/patients.json --report output/report.txt --plots output/plots

echo "5. Запуск unit-тестов"
python -m unittest discover -s tests -v

echo "Все сценарии выполнены."
