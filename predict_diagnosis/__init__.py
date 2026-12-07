#!/usr/bin/env python3

"""
Predict Diagnosis — система поддержки принятия диагностических решений

Курсовая работа: Проектирование и программная реализация структур данных для автоматизированой обработки
 формализованного анамнеза с применением метода анализа иерархий (AHP) и метрики Манхэттена.
"""

from .constants import (
    SYMPTOMS,
    DISEASES,
    PAIRWISE_MATRIX,
    DISEASE_SYMPTOM_MATRIX,
    RI_TABLE,
    CR_THRESHOLD,
    MIN_SCORE,
    MAX_SCORE,
)
from .functions import calculate_ahp_weights, manhattan_distance, predict
from .validation import normalize_symptoms, validate_patient, validate_patients

__version__ = "0.0.1"

__all__ = [
    "SYMPTOMS",
    "DISEASES",
    "PAIRWISE_MATRIX",
    "DISEASE_SYMPTOM_MATRIX",
    "RI_TABLE",
    "CR_THRESHOLD",
    "MIN_SCORE",
    "MAX_SCORE",
    "calculate_ahp_weights",
    "manhattan_distance",
    "predict",
    "normalize_symptoms",
    "validate_patient",
    "validate_patients",
]
