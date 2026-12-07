#!/usr/bin/env python3

"""
Модуль functions.py: математическое ядро программы

Реализует метод анализа иерархий (AHP) для расчёта весов признаков
и взвешенную метрику Манхэттена для сопоставления анамнезов.
"""

import numpy as np

from .constants import (
    RI_TABLE,
    CR_THRESHOLD,
)


def calculate_ahp_weights(matrix):
    """
    Рассчитывает веса критериев методом анализа иерархий (Т. Саати)

    Шаги: нормализация столбцов, усреднение строк, проверка согласованности
    через максимальное собственное значение, CI и CR.

    :param matrix: квадратная матрица парных сравнений (numpy.ndarray, N×N, N >= 2)
    :return: кортеж (weights, cr, is_consistent): веса признаков (сумма = 1),
             отношение согласованности CR и флаг надёжности (CR < CR_THRESHOLD)
    :raises ValueError: если матрица не квадратная или меньше 2×2
    """
    if matrix.ndim != 2 or matrix.shape[0] != matrix.shape[1]:
        raise ValueError("Матрица парных сравнений должна быть квадратной.")
    n = matrix.shape[0]
    if n < 2:
        raise ValueError("Матрица парных сравнений должна быть не меньше 2×2.")

    # Нормализация столбцов
    col_sums = matrix.sum(axis=0)
    normalized = matrix / col_sums

    # Веса - среднее арифметическое по строкам нормализованной матрицы
    weights = normalized.mean(axis=1)

    # Проверка согласованности
    weighted_sums = (matrix @ weights) / weights  # @ — матричное умножение
    lambda_max = weighted_sums.mean()
    ci = (lambda_max - n) / (n - 1)
    ri = RI_TABLE.get(n, 1.49)
    cr = ci / ri

    return weights, cr, cr < CR_THRESHOLD


def manhattan_distance(vector_a, vector_b, weights):
    """
    Взвешенное манхэттенское расстояние между двумя анамнезами

    D(a, b) = sum( w_i * |a_i - b_i| )

    :param vector_a: вектор признаков первого анамнеза (numpy.ndarray)
    :param vector_b: вектор признаков второго анамнеза (numpy.ndarray)
    :param weights: весовые коэффициенты признаков (numpy.ndarray)
    :return: неотрицательное взвешенное расстояние (float)
    """
    diff = np.abs(np.asarray(vector_a) - np.asarray(vector_b))
    return float(diff @ weights)


def predict(patient_vector, disease_matrix, symptom_weights):
    """
    Возвращает массив скоринга для каждой болезни (система оценки по баллам)

    Штраф k-го заболевания - взвешенное манхэттенское расстояние между
    вектором пациента и эталонным профилем заболевания. Сходство считается
    как score = 1 / (1 + penalty), что даёт значения в интервале (0; 1].

    :param patient_vector: вектор симптомов пациента (numpy.ndarray)
    :param disease_matrix: эталонная матрица «болезнь × симптом» (numpy.ndarray)
    :param symptom_weights: веса симптомов, полученные методом AHP (numpy.ndarray)
    :return: массив баллов сходства для каждой болезни (numpy.ndarray)
    """
    diff = np.abs(disease_matrix - patient_vector)
    penalties = diff @ symptom_weights
    scores = 1 / (1 + penalties)
    return scores


if __name__ == '__main__':
    pass
