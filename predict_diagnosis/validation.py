#!/usr/bin/env python3

"""
Модуль validation.py: нормализация и валидация признаков анамнеза.

Проверяет структуру записей пациентов, типы и диапазоны значений
(четырёхбалльная шкала 0–3), подставляет значения по умолчанию для
отсутствующих симптомов и отбраковывает некорректные записи.
"""

from .constants import *

# Максимально допустимый возраст пациента (лет)
MAX_AGE = 120


def normalize_symptoms(raw_symptoms, patient_name="пациент"):
    """
    Нормализует словарь симптомов пациента к полному набору признаков.

    Отсутствующие симптомы приравниваются к 0 (см. README), целочисленные
    float-значения (например 2.0) приводятся к int.

    :param raw_symptoms: словарь «симптом: балл» из записи пациента (или None)
    :param patient_name: имя пациента для текста ошибки
    :return: словарь с полным набором ключей SYMPTOMS и значениями int 0–3
    :raises ValueError: если тип или диапазон значения некорректен
    """
    if raw_symptoms is None:
        raw_symptoms = {}
    if not isinstance(raw_symptoms, dict):
        raise ValueError(f"{patient_name}: поле 'symptoms' должно быть объектом (словарём).")

    normalized = {}
    for symptom in SYMPTOMS:
        value = raw_symptoms.get(symptom, 0)
        # bool — подкласс int, но логическое значение баллом быть не может
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(
                f"{patient_name}: значение '{symptom}' должно быть числом "
                f"{MIN_SCORE}–{MAX_SCORE} (получено {value!r})."
            )
        if isinstance(value, float) and not value.is_integer():
            raise ValueError(
                f"{patient_name}: значение '{symptom}' должно быть целым баллом "
                f"{MIN_SCORE}–{MAX_SCORE} (получено {value!r})."
            )
        value = int(value)
        if not MIN_SCORE <= value <= MAX_SCORE:
            raise ValueError(
                f"{patient_name}: балл '{symptom}' вне шкалы "
                f"{MIN_SCORE}–{MAX_SCORE} (получено {value})."
            )
        normalized[symptom] = value
    return normalized


def validate_patient(record):
    """
    Валидирует и нормализует одну запись пациента.

    :param record: словарь с полями 'name', 'age', 'symptoms' из JSON
    :return: кортеж (patient, warnings): нормализованная запись
             и список предупреждений (например, о неизвестных симптомах)
    :raises ValueError: если запись структурно некорректна
    """
    if not isinstance(record, dict):
        raise ValueError("запись пациента должна быть JSON-объектом (словарём).")

    name = record.get("name", "Не указан")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("поле 'name' должно быть непустой строкой.")

    age = record.get("age")
    if age is not None:
        if isinstance(age, bool) or not isinstance(age, int) or not 0 <= age <= MAX_AGE:
            raise ValueError(f"{name}: поле 'age' должно быть целым числом 0–{MAX_AGE}.")

    symptoms = normalize_symptoms(record.get("symptoms"), name)

    warnings = []
    raw_symptoms = record.get("symptoms") or {}
    for key in raw_symptoms:
        if key not in SYMPTOMS:
            warnings.append(f"{name}: неизвестный симптом '{key}' проигнорирован.")

    patient = {"name": name, "symptoms": symptoms}
    if age is not None:
        patient["age"] = age
    return patient, warnings


def validate_patients(data):
    """
    Валидирует весь список записей, загруженных из JSON-файла.

    Некорректные записи пропускаются с описанием причины, корректные —
    нормализуются, чтобы вычисления работали с чистыми данными.

    :param data: результат json.load (ожидается список словарей)
    :return: кортеж (patients, problems): список нормализованных записей
             и список текстовых описаний ошибок и предупреждений
    :raises ValueError: если корневая структура JSON не является списком
    """
    if not isinstance(data, list):
        raise ValueError("корневой элемент JSON должен быть массивом пациентов.")

    patients, problems = [], []
    for index, record in enumerate(data, start=1):
        try:
            patient, warnings = validate_patient(record)
        except ValueError as error:
            problems.append(f"запись №{index} пропущена: {error}")
            continue
        patients.append(patient)
        problems.extend(warnings)
    return patients, problems


