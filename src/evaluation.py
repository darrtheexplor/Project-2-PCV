import numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
RESULTS = BASE / "results"

METRICS = [
    ("Tinggi Badan", "subject_height_cm"),
    ("Lebar Papan", "object_width_cm"),
    ("Tinggi Papan", "object_height_cm")
]


def input_size(label):
    while True:
        try:
            value = float(
                input(
                    f"{label} asli (cm): "
                ).replace(",", ".")
            )

            if np.isfinite(value) and value > 0:
                return value

        except ValueError:
            pass

        print("Masukkan angka positif.")


def main():
    print("=== STEREO MEASUREMENT EVALUATION ===")

    path = RESULTS / "measurements.csv"

    if not path.exists() or not path.stat().st_size:
        print("Jalankan main.py terlebih dahulu.")
        return

    data = np.atleast_1d(np.genfromtxt(
        path,
        delimiter=",",
        names=True,
        dtype=float
    ))

    if not {
        key for _, key in METRICS
    }.issubset(data.dtype.names or ()):

        print("Format measurements.csv tidak sesuai.")
        return

    if data.size == 0:
        print("Belum ada data pengukuran.")
        return

    rows = []
    errors = []

    for label, column in METRICS:

        print("\n" + "=" * 40)
        print(label.upper())
        print("=" * 40)

        actual = input_size(label)

        values = data[column]

        valid = values[
            np.isfinite(values) & (values > 0)
        ]

        if len(valid) == 0:
            print("Tidak ada pengukuran valid.")

            rows.append([
                label, actual, "N/A", "N/A", "N/A",
                "N/A", "N/A", 0, len(values), 0
            ])

            continue

        measured = np.median(valid)
        mean = np.mean(valid)
        std = np.std(valid)

        absolute_error = abs(actual - measured)

        percentage_error = (
            absolute_error / actual * 100
        )

        valid_percentage = (
            len(valid) / len(values) * 100
        )

        errors.append(percentage_error)

        print(f"Ukuran asli     : {actual:.2f} cm")
        print(f"Hasil kamera    : {measured:.2f} cm")
        print(f"Rata-rata       : {mean:.2f} cm")
        print(f"Standar deviasi : {std:.2f} cm")
        print(f"Error absolut   : {absolute_error:.2f} cm")
        print(f"Persentase error: {percentage_error:.2f}%")
        print(f"Frame valid     : {len(valid)}/{len(values)}")
        print(f"Validitas frame : {valid_percentage:.2f}%")

        rows.append([
            label,
            actual,
            round(measured, 4),
            round(mean, 4),
            round(std, 4),
            round(absolute_error, 4),
            round(percentage_error, 4),
            len(valid),
            len(values),
            round(valid_percentage, 4)
        ])

    np.savetxt(
        RESULTS / "evaluation.csv",
        rows,
        delimiter=",",
        fmt="%s",
        header=(
            "metric,actual_cm,measured_median_cm,"
            "mean_cm,std_cm,absolute_error_cm,"
            "percentage_error,valid_frames,"
            "total_frames,valid_percentage"
        ),
        comments=""
    )

    print("\n" + "=" * 40)
    print("EVALUATION FINISHED")
    print("=" * 40)

    if errors:
        mape = np.mean(errors)

        print(f"MAPE          : {mape:.2f}%")
        print(f"Dimensi valid : {len(errors)}/3")
    else:
        print("Tidak ada hasil pengukuran valid.")

    print("Hasil tersimpan di results/evaluation.csv")


if __name__ == "__main__":
    main()