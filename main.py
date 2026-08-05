import csv
import json
from pathlib import Path

import numpy as np


# Locate project folders relative to this file
BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "data" / "student_scores.csv"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_FILE = OUTPUT_DIR / "report.json"


def load_student_data(file_path: Path) -> list[dict[str, str]]:
    """Read student records from a CSV file."""

    if not file_path.exists():
        raise FileNotFoundError(f"Dataset not found: {file_path}")

    with file_path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)


def create_report(rows: list[dict[str, str]]) -> dict:
    """Calculate student and subject statistics."""

    student_names = [row["student"] for row in rows]

    scores = np.array(
        [
            [
                int(row["math"]),
                int(row["statistics"]),
                int(row["programming"]),
            ]
            for row in rows
        ],
        dtype=float,
    )

    subject_names = ["math", "statistics", "programming"]

    subject_averages = scores.mean(axis=0)
    student_averages = scores.mean(axis=1)

    highest_student_index = student_averages.argmax()
    lowest_student_index = student_averages.argmin()

    overall_average = scores.mean()

    students_above_average = [
        name
        for name, average in zip(student_names, student_averages)
        if average > overall_average
    ]

    report = {
        "total_students": len(student_names),
        "overall_average": round(float(overall_average), 2),
        "subject_averages": {
            subject: round(float(average), 2)
            for subject, average in zip(subject_names, subject_averages)
        },
        "highest_average_student": {
            "name": student_names[highest_student_index],
            "average": round(float(student_averages[highest_student_index]), 2),
        },
        "lowest_average_student": {
            "name": student_names[lowest_student_index],
            "average": round(float(student_averages[lowest_student_index]), 2),
        },
        "students_above_overall_average": students_above_average,
    }

    return report


def save_report(report: dict, file_path: Path) -> None:
    """Save the generated report as JSON."""

    file_path.parent.mkdir(parents=True, exist_ok=True)

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)


def main() -> None:
    """Run the CSV-to-JSON reporting workflow."""

    rows = load_student_data(INPUT_FILE)

    print("Raw CSV rows:")
    for row in rows:
        print(row)

    print(f"\nTotal students: {len(rows)}")

    if rows:
        print("\nData types before conversion:")
        print("Row:", type(rows[0]))
        print("Student:", type(rows[0]["student"]))
        print("Math score:", type(rows[0]["math"]))

    report = create_report(rows)
    save_report(report, OUTPUT_FILE)

    print("\nGenerated report:")
    print(json.dumps(report, indent=4))

    print(f"\nReport saved to:\n{OUTPUT_FILE}")


if __name__ == "__main__":
    main()