
import numpy as np
from pathlib import Path

from measurement import StereoMeasurement


# ==========================================
# 1. KONFIGURASI
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

MEASUREMENT_FILE = BASE_DIR / "results" / "measurements.csv"

OUTPUT_FILE = BASE_DIR / "results" / "evaluation.csv"

METRICS = [
    ("Subject Height", "subject_height_cm"),
    ("Object Length", "object_length_cm"),
    ("Object Width", "object_width_cm"),
    ("Object Height", "object_height_cm")
]


# ==========================================
# 2. INPUT UKURAN ASLI
# ==========================================

def input_actual_size(label):

    while True:

        try:

            value = float(
                input(
                    f"{label} (cm): "
                ).replace(",", ".")
            )

            if np.isfinite(value) and value > 0:

                return value

            print("Ukuran harus lebih dari 0.")

        except ValueError:

            print("Masukkan angka yang valid.")


# ==========================================
# 3. STATISTIK PENGUKURAN
# ==========================================

def calculate_statistics(values):

    values = np.atleast_1d(
        np.asarray(values, dtype=np.float64)
    )

    valid = values[
        np.isfinite(values) &
        (values > 0)
    ]

    if len(valid) == 0:

        return None

    return {

        "median": float(np.median(valid)),

        "mean": float(np.mean(valid)),

        "std": float(np.std(valid)),

        "min": float(np.min(valid)),

        "max": float(np.max(valid)),

        "valid_frames": len(valid),

        "total_frames": len(values),

        "valid_percentage": (
            len(valid) / len(values) * 100
        )
    }


# ==========================================
# 4. SIMULATION TEST
# ==========================================

def simulation_test():

    print("\n=== SIMULATION TEST ===")

    # Data simulasi, bukan hasil kamera asli

    sample = np.array([
        159.0,
        160.0,
        161.0,
        160.0,
        160.0,
        np.nan
    ])

    stats = calculate_statistics(sample)

    measurement = StereoMeasurement()

    error = measurement.calculate_error(
        actual_cm=162.0,
        measured_cm=stats["median"]
    )

    print("Actual size: 162.00 cm")

    print(
        f"Median measurement: "
        f"{stats['median']:.2f} cm"
    )

    print(
        f"Valid frames: "
        f"{stats['valid_frames']}/"
        f"{stats['total_frames']}"
    )

    print(
        f"Valid percentage: "
        f"{stats['valid_percentage']:.2f}%"
    )

    print(
        f"Absolute error: "
        f"{error['absolute_error_cm']:.2f} cm"
    )

    print(
        f"Percentage error: "
        f"{error['percentage_error']:.2f}%"
    )

    assert np.isclose(
        stats["median"], 160.0
    )

    assert stats["valid_frames"] == 5

    assert np.isclose(
        error["absolute_error_cm"], 2.0
    )

    assert calculate_statistics(
        [np.nan, 0, -1]
    ) is None

    print("\nEVALUATION READY")


# ==========================================
# 5. PROGRAM UTAMA
# ==========================================

def main():

    print("=== STEREO MEASUREMENT EVALUATION ===")

    if (
        not MEASUREMENT_FILE.exists()
        or MEASUREMENT_FILE.stat().st_size == 0
    ):

        print("File measurements.csv belum tersedia.")
        print("Jalankan main.py dengan video asli.")

        simulation_test()

        return

    # ======================================
    # 6. MEMBACA DATA CSV
    # ======================================

    try:

        data = np.genfromtxt(
            MEASUREMENT_FILE,
            delimiter=",",
            names=True,
            dtype=np.float64,
            encoding="utf-8"
        )

    except (OSError, ValueError) as e:

        print("Gagal membaca CSV:", e)

        return

    data = np.atleast_1d(data)

    if data.size == 0:

        print("Tidak ada data pengukuran.")

        return

    required_columns = [
        column for _, column in METRICS
    ]

    if not set(required_columns).issubset(
        data.dtype.names or ()
    ):

        print("Format CSV tidak sesuai.")

        return

    print(
        "Total processed frames:",
        len(data)
    )

    # ======================================
    # 7. INPUT GROUND TRUTH
    # ======================================

    print("\n=== INPUT UKURAN ASLI ===")
    print("Gunakan hasil pengukuran manual.")

    actual_sizes = {}

    for label, column in METRICS:

        actual_sizes[column] = (
            input_actual_size(label)
        )

    # ======================================
    # 8. EVALUASI
    # ======================================

    measurement = StereoMeasurement()

    results = []

    percentage_errors = []

    print("\n=== EVALUATION RESULTS ===")

    for label, column in METRICS:

        actual = actual_sizes[column]

        stats = calculate_statistics(
            data[column]
        )

        print(f"\n{label}")

        if stats is None:

            print("Tidak ada pengukuran valid.")

            results.append([

                label,
                actual,
                "N/A",
                "N/A",
                "N/A",
                "N/A",
                "N/A",
                0,
                len(data),
                0
            ])

            continue

        measured = stats["median"]

        error = measurement.calculate_error(
            actual,
            measured
        )

        absolute_error = (
            error["absolute_error_cm"]
        )

        percentage_error = (
            error["percentage_error"]
        )

        percentage_errors.append(
            percentage_error
        )

        print(f"Actual     : {actual:.2f} cm")
        print(f"Measured   : {measured:.2f} cm")
        print(f"Abs. Error : {absolute_error:.2f} cm")
        print(f"Error (%)  : {percentage_error:.2f}%")
        print(f"Std. Dev.  : {stats['std']:.2f} cm")

        print(
            f"Valid Frame: "
            f"{stats['valid_frames']}/"
            f"{stats['total_frames']}"
        )

        results.append([

            label,

            f"{actual:.4f}",

            f"{measured:.4f}",

            f"{stats['mean']:.4f}",

            f"{stats['std']:.4f}",

            f"{absolute_error:.4f}",

            f"{percentage_error:.4f}",

            stats["valid_frames"],

            stats["total_frames"],

            f"{stats['valid_percentage']:.4f}"
        ])

    # ======================================
    # 9. SIMPAN HASIL EVALUASI
    # ======================================

    header = (
        "metric,"
        "actual_cm,"
        "measured_median_cm,"
        "mean_cm,"
        "std_cm,"
        "absolute_error_cm,"
        "percentage_error,"
        "valid_frames,"
        "total_frames,"
        "valid_percentage"
    )

    np.savetxt(
        OUTPUT_FILE,
        np.asarray(results, dtype=str),
        delimiter=",",
        header=header,
        comments="",
        fmt="%s"
    )

    # ======================================
    # 10. RINGKASAN
    # ======================================

    print("\n=== SUMMARY ===")

    if percentage_errors:

        mape = np.mean(
            percentage_errors
        )

        print(f"MAPE: {mape:.2f}%")

        print(
            "Evaluated metrics:",
            len(percentage_errors),
            "/ 4"
        )

    else:

        print("MAPE tidak dapat dihitung.")

    print("\nFile tersimpan:", OUTPUT_FILE)

    print("EVALUATION FINISHED")


if __name__ == "__main__":

    main()
