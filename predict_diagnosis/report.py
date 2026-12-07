#!/usr/bin/env python3

"""
Модуль report.py: формирование отчёта и визуализация результатов анализа

Строит текстовый отчёт (консоль / файл) и графики matplotlib:
матрицу парных сравнений, веса признаков AHP и вероятности диагнозов
"""

from pathlib import Path

from .constants import SYMPTOMS


def format_patient_report(patient, results):
    """
    Формирует текстовый блок результатов по одному пациенту.

    :param patient: нормализованная запись пациента (словарь)
    :param results: список кортежей (болезнь, балл, вероятность),
                    отсортированный по убыванию балла
    :return: многострочная строка с таблицей и итожным диагнозом
    """
    lines = [
        f"Пациент: {patient.get('name', 'Не указан')}, {patient.get('age', '?')} лет",
        "",
        "Результаты:",
        f"{'Заболевание':<20} | {'Балл':<8} | {'Вероятность'}",
    ]
    for name, score, prob in results:
        lines.append(f"{name:<20} | {score:<8.2f} | {prob * 100:.1f}%")
    lines += ["", f"Наиболее вероятный диагноз: {results[0][0]}", ""]
    return "\n".join(lines)


def build_text_report(source_file, weights, cr, is_consistent, patient_reports):
    """
    Собирает полный текстовый отчёт по всем пациентам.

    :param source_file: путь к файлу исходных данных
    :param weights: веса признаков, полученные методом AHP (numpy.ndarray)
    :param cr: отношение согласованности матрицы парных сравнений
    :param is_consistent: флаг согласованности матрицы
    :param patient_reports: список текстовых блоков по пациентам
    :return: полный текст отчёта (str)
    """
    status = "согласована" if is_consistent else "требует проверки"
    lines = [
        "ПРОГРАММА ДИАГНОСТИКИ",
        f"Загрузка данных из файла: {source_file}",
        f"Матрица симптомов: CR={cr:.3f} ({status})",
        "",
        "Веса признаков (AHP):",
    ]
    for symptom, weight in zip(SYMPTOMS, weights):
        lines.append(f"  {symptom:<15} {weight:.3f}")
    lines.append("")
    lines.extend(patient_reports)
    return "\n".join(lines)


def save_text_report(text, path):
    """
    Сохраняет текстовый отчёт в файл (каталоги создаются автоматически)

    :param text: полный текст отчёта
    :param path: путь к файлу отчёта (str или Path)
    :return: путь к сохранённому файлу (Path)
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _get_pyplot():
    """
    Функция безопасной настройки сохранения графиков из консоли,
    а так же проверка установки matplotlib

    :return: модуль matplotlib.pyplot
    :raises ImportError: если matplotlib не установлен
    """
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError as error:
        raise ImportError(
            "Для визуализации нужен matplotlib: pip install matplotlib"
        ) from error
    return plt


def plot_ahp(pairwise_matrix, weights, path, symptoms=SYMPTOMS):
    """
    Строит график работы AHP: матрица парных сравнений + веса признаков

    :param pairwise_matrix: матрица парных сравнений (numpy.ndarray)
    :param weights: веса признаков (numpy.ndarray)
    :param path: путь к сохраняемому PNG-файлу
    :param symptoms: подписи признаков (список строк)
    :return: путь к сохранённому файлу (Path)
    """
    plt = _get_pyplot()
    fig, (ax_matrix, ax_weights) = plt.subplots(1, 2, figsize=(12, 5))

    image = ax_matrix.imshow(pairwise_matrix, cmap="YlOrRd")
    ax_matrix.set_xticks(range(len(symptoms)), labels=symptoms, rotation=45, ha="right")
    ax_matrix.set_yticks(range(len(symptoms)), labels=symptoms)
    ax_matrix.set_title("Матрица парных сравнений")
    for i in range(pairwise_matrix.shape[0]):
        for j in range(pairwise_matrix.shape[1]):
            ax_matrix.text(j, i, f"{pairwise_matrix[i, j]:.2f}",
                           ha="center", va="center", fontsize=8)
    fig.colorbar(image, ax=ax_matrix, shrink=0.8)

    bars = ax_weights.bar(symptoms, weights, color="steelblue")
    ax_weights.set_title("Веса признаков (AHP)")
    ax_weights.set_ylabel("Вес")
    ax_weights.set_ylim(0, max(weights) * 1.2)
    ax_weights.tick_params(axis="x", rotation=45)
    for bar, weight in zip(bars, weights):
        ax_weights.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                        f"{weight:.3f}", ha="center", va="bottom", fontsize=9)

    fig.suptitle("Метод анализа иерархий: оценка значимости признаков")
    fig.tight_layout()
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def plot_probabilities(patient_name, results, path):
    """
    Строит горизонтальную диаграмму вероятностей диагнозов пациента

    :param patient_name: имя пациента для заголовка
    :param results: список кортежей (болезнь, балл, вероятность),
                    отсортированный по убыванию балла
    :param path: путь к сохраняемому PNG-файлу
    :return: путь к сохранённому файлу (Path)
    """
    plt = _get_pyplot()
    names = [name for name, _, _ in results][::-1]
    probs = [prob * 100 for _, _, prob in results][::-1]
    colors = ["steelblue"] * len(names)
    colors[-1] = "indianred"  # наиболее вероятный диагноз

    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.barh(names, probs, color=colors)
    ax.set_xlabel("Вероятность, %")
    ax.set_xlim(0, max(probs) * 1.25)
    ax.set_title(f"Вероятности диагнозов — {patient_name}")
    for bar, prob in zip(bars, probs):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                f"{prob:.1f}%", va="center", fontsize=9)

    fig.tight_layout()
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


if __name__ == '__main__':
    pass
