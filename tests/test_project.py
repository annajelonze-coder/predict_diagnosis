#!/usr/bin/env python3
"""Основные проверки математического ядра и обработки анамнеза."""

import unittest

import numpy as np

from predict_diagnosis import (
    DISEASE_SYMPTOM_MATRIX, PAIRWISE_MATRIX, SYMPTOMS,
    calculate_ahp_weights, manhattan_distance, normalize_symptoms,
    predict, validate_patient, validate_patients,
)


class TestProject(unittest.TestCase):
    def test_ahp_weights_are_normalized_and_consistent(self):
        weights, cr, consistent = calculate_ahp_weights(PAIRWISE_MATRIX)
        self.assertAlmostEqual(float(weights.sum()), 1.0, places=10)
        self.assertTrue(np.all(weights > 0))
        self.assertTrue(consistent)
        self.assertAlmostEqual(cr, 0.107, places=3)

    def test_weighted_manhattan_distance(self):
        distance = manhattan_distance([3, 0, 2, 0, 1], [3, 0, 3, 0, 0], np.full(5, 0.2))
        self.assertAlmostEqual(distance, 0.4)

    def test_prediction_perfect_match(self):
        weights, _, _ = calculate_ahp_weights(PAIRWISE_MATRIX)
        scores = predict(DISEASE_SYMPTOM_MATRIX[1], DISEASE_SYMPTOM_MATRIX, weights)
        self.assertAlmostEqual(float(scores[1]), 1.0)

    def test_symptom_normalization_and_invalid_boolean(self):
        normalized = normalize_symptoms({"temperature": 2.0})
        self.assertEqual(normalized["temperature"], 2)
        self.assertEqual(set(normalized), set(SYMPTOMS))
        with self.assertRaises(ValueError):
            normalize_symptoms({"cough": True})

    def test_patient_validation_handles_null_and_unknown_symptoms(self):
        patient, warnings = validate_patient({"name": "Тест", "symptoms": {"temperature": 1, "headache": 2}})
        self.assertEqual(patient["symptoms"]["temperature"], 1)
        self.assertTrue(any("headache" in warning for warning in warnings))
        patient, _ = validate_patient({"name": "Пусто", "symptoms": None})
        self.assertTrue(all(value == 0 for value in patient["symptoms"].values()))

    def test_invalid_patient_is_skipped(self):
        patients, problems = validate_patients([
            {"name": "Хороший", "symptoms": {"temperature": 1}},
            {"name": "Плохой", "symptoms": {"temperature": 9}},
        ])
        self.assertEqual(len(patients), 1)
        self.assertEqual(len(problems), 1)


if __name__ == "__main__":
    unittest.main()
