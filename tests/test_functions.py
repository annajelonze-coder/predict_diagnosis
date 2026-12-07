#!/usr/bin/env python3

"""Unit-тесты математического ядра: AHP и взвешенная метрика Манхэттена."""

import unittest

import numpy as np

from predict_diagnosis.constants import (
    DISEASES,
    DISEASE_SYMPTOM_MATRIX,
    PAIRWISE_MATRIX,
    SYMPTOMS,
)
from predict_diagnosis.functions import (
    calculate_ahp_weights,
    manhattan_distance,
    predict,
)


class TestAHP(unittest.TestCase):
    """Проверка расчёта весов методом анализа иерархий."""

    def setUp(self):
        self.weights, self.cr, self.consistent = calculate_ahp_weights(PAIRWISE_MATRIX)

    def test_weights_sum_to_one(self):
        self.assertAlmostEqual(float(self.weights.sum()), 1.0, places=10)

    def test_weights_positive(self):
        self.assertTrue(np.all(self.weights > 0))

    def test_cr_reference_value(self):
        # Контрольное значение из пояснительной записки (Приложение Г): CR=0.107
        self.assertAlmostEqual(self.cr, 0.107, places=3)

    def test_matrix_is_consistent(self):
        self.assertTrue(self.consistent)

    def test_temperature_has_max_weight(self):
        self.assertEqual(int(np.argmax(self.weights)), SYMPTOMS.index("temperature"))

    def test_inconsistent_matrix_detected(self):
        # Логическое противоречие: A > Б, Б > В, но В > A
        bad = np.array([
            [1,   3,   1/3],
            [1/3, 1,   3],
            [3,   1/3, 1]
        ])
        _, cr, consistent = calculate_ahp_weights(bad)
        self.assertFalse(consistent)
        self.assertGreater(cr, 0.12)

    def test_non_square_matrix_raises(self):
        with self.assertRaises(ValueError):
            calculate_ahp_weights(np.ones((2, 3)))

    def test_too_small_matrix_raises(self):
        with self.assertRaises(ValueError):
            calculate_ahp_weights(np.ones((1, 1)))


class TestManhattan(unittest.TestCase):
    """Проверка взвешенного манхэттенского расстояния и скоринга."""

    def setUp(self):
        self.weights, _, _ = calculate_ahp_weights(PAIRWISE_MATRIX)

    def test_known_distance(self):
        a = np.array([3, 0, 2, 0, 1])
        b = np.array([3, 0, 3, 0, 0])
        uniform = np.full(5, 0.2)
        # |diff| = [0, 0, 1, 0, 1] -> D = 0.2 * 2 = 0.4
        self.assertAlmostEqual(manhattan_distance(a, b, uniform), 0.4, places=10)

    def test_zero_distance_for_identical_vectors(self):
        a = np.array([1, 2, 3, 0, 1])
        uniform = np.full(5, 0.2)
        self.assertAlmostEqual(manhattan_distance(a, a, uniform), 0.0, places=10)

    def test_symmetry(self):
        a = np.array([3, 0, 2, 0, 1])
        b = np.array([1, 2, 0, 3, 0])
        self.assertAlmostEqual(
            manhattan_distance(a, b, self.weights),
            manhattan_distance(b, a, self.weights),
            places=10,
        )

    def test_predict_perfect_match_scores_one(self):
        # Пациент полностью совпадает с эталоном ангины -> штраф 0, балл 1
        patient = DISEASE_SYMPTOM_MATRIX[1].copy()
        scores = predict(patient, DISEASE_SYMPTOM_MATRIX, self.weights)
        self.assertAlmostEqual(float(scores[1]), 1.0, places=10)
        self.assertTrue(np.all((scores > 0) & (scores <= 1)))

    def test_predict_consistent_with_manhattan(self):
        # Скоринг связан с метрикой: score_k = 1 / (1 + D_k)
        patient = np.array([3, 0, 2, 0, 1])
        scores = predict(patient, DISEASE_SYMPTOM_MATRIX, self.weights)
        for k in range(len(DISEASES)):
            distance = manhattan_distance(patient, DISEASE_SYMPTOM_MATRIX[k], self.weights)
            self.assertAlmostEqual(float(scores[k]), 1 / (1 + distance), places=10)

    def test_reference_scores(self):
        # Контрольные баллы пациента Иванов И.И. (Приложение Г пояснительной записки)
        patient = np.array([3, 0, 2, 0, 1])
        scores = predict(patient, DISEASE_SYMPTOM_MATRIX, self.weights)
        expected = {"Грипп": 0.76, "Ангина": 0.85, "ОРВИ": 0.47,
                    "Бронхит": 0.38, "Пневмония": 0.42}
        for name, score in zip(DISEASES, scores):
            self.assertAlmostEqual(float(score), expected[name], places=2)


if __name__ == "__main__":
    unittest.main()
