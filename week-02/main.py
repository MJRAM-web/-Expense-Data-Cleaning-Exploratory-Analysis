from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

study_hours = np.array([1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0])
quiz_marks = np.array([42, 48, 55, 62, 68, 74, 81, 88], dtype=float)


def descriptive_statistics(values):
    values = np.asarray(values, dtype=float)
    return {
        "count": int(values.size),
        "mean": float(np.mean(values)),
        "median": float(np.median(values)),
        "population_variance_ddof_0": float(np.var(values, ddof=0)),
        "sample_variance_ddof_1": float(np.var(values, ddof=1)),
        "population_standard_deviation_ddof_0": float(np.std(values, ddof=0)),
        "sample_standard_deviation_ddof_1": float(np.std(values, ddof=1)),
    }


def safe_pearson_correlation(a, b):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    if a.size != b.size:
        raise ValueError("Both paired vectors must have the same length.")
    if a.size < 2 or np.std(a) == 0 or np.std(b) == 0:
        return None
    return float(np.corrcoef(a, b)[0, 1])


def gradient_descent(x, y, learning_rate, iterations=500):
    """Fit y = weight*x_scaled + bias by minimizing mean squared error."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    x_scaled = (x - x.mean()) / x.std()
    weight, bias = 0.0, float(y.mean())
    losses = []
    n = len(x_scaled)

    for _ in range(iterations):
        errors = (weight * x_scaled + bias) - y
        losses.append(float(np.mean(errors ** 2)))
        dw = (2.0 / n) * np.sum(errors * x_scaled)
        db = (2.0 / n) * np.sum(errors)
        weight -= learning_rate * dw
        bias -= learning_rate * db

    final_loss = float(np.mean((weight * x_scaled + bias - y) ** 2))
    losses.append(final_loss)
    return weight, bias, losses, final_loss


def main():
    hours_stats = descriptive_statistics(study_hours)
    marks_stats = descriptive_statistics(quiz_marks)

    vector_a = np.array([1, 2, 3])
    vector_b = np.array([4, 5, 6])
    small_vector_dot = float(np.dot(vector_a, vector_b))
    paired_dot = float(np.dot(study_hours, quiz_marks))
    covariance = float(np.cov(study_hours, quiz_marks, ddof=1)[0, 1])
    correlation = safe_pearson_correlation(study_hours, quiz_marks)

    gd_001 = gradient_descent(study_hours, quiz_marks, 0.01)
    gd_01 = gradient_descent(study_hours, quiz_marks, 0.1)

    loss_history = pd.DataFrame({
        "iteration": range(len(gd_001[2])),
        "loss_lr_0_01": gd_001[2],
        "loss_lr_0_1": gd_01[2],
    })
    loss_history.to_csv(OUTPUT_DIR / "loss_history.csv", index=False)

    plt.figure(figsize=(9, 5))
    plt.plot(loss_history["iteration"], loss_history["loss_lr_0_01"], label="Learning rate = 0.01")
    plt.plot(loss_history["iteration"], loss_history["loss_lr_0_1"], label="Learning rate = 0.1")
    plt.title("Gradient Descent: Loss vs Iteration")
    plt.xlabel("Iteration")
    plt.ylabel("Mean Squared Error (MSE)")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "loss_comparison.png", dpi=160)
    plt.close()

    outlier_hours = study_hours.copy()
    outlier_hours[-1] = 25.0
    outlier_stats = descriptive_statistics(outlier_hours)

    constant_vector = np.array([5, 5, 5, 5, 5, 5, 5, 5], dtype=float)
    constant_stats = descriptive_statistics(constant_vector)
    constant_corr = safe_pearson_correlation(constant_vector, quiz_marks)

    stats_rows = [
        {"variable": "study_hours", **hours_stats},
        {"variable": "quiz_marks", **marks_stats},
    ]
    pd.DataFrame(stats_rows).to_csv(OUTPUT_DIR / "descriptive_statistics.csv", index=False)

    checkpoints = [0, 1, 10, 50, 100, 250, 500]
    lines = [
        "WEEK 02 - STUDY-TIME STATISTICS AND GRADIENT DESCENT",
        "=" * 58, "",
        f"study_hours = {study_hours.tolist()}",
        f"quiz_marks  = {quiz_marks.tolist()}",
        "", "DESCRIPTIVE STATISTICS",
    ]
    for name, stats in [("Study hours", hours_stats), ("Quiz marks", marks_stats)]:
        lines.append(name + ":")
        for key, value in stats.items():
            lines.append(f"  {key}: {value:.6f}" if isinstance(value, float) else f"  {key}: {value}")

    lines += [
        "", "VECTOR AND PAIRED-DATA CALCULATIONS",
        f"Small vector dot product [1,2,3] dot [4,5,6] = {small_vector_dot:.6f}",
        f"Paired-data dot product = {paired_dot:.6f}",
        f"Sample covariance (ddof=1) = {covariance:.6f}",
        f"Pearson correlation = {correlation:.6f}",
        "", "GRADIENT DESCENT (500 ITERATIONS)",
        f"Learning rate 0.01 final MSE = {gd_001[3]:.8f}",
        f"Learning rate 0.1 final MSE = {gd_01[3]:.8f}",
        "Selected loss checkpoints:",
    ]
    for i in checkpoints:
        lines.append(f"  iteration {i}: lr 0.01 = {gd_001[2][i]:.6f}; lr 0.1 = {gd_01[2][i]:.6f}")

    lines += [
        "", "OUTLIER TEST (5.0 replaced by 25.0)",
        f"Mean: original {hours_stats['mean']:.6f}; with outlier {outlier_stats['mean']:.6f}",
        f"Median: original {hours_stats['median']:.6f}; with outlier {outlier_stats['median']:.6f}",
        f"Population variance: original {hours_stats['population_variance_ddof_0']:.6f}; "
        f"with outlier {outlier_stats['population_variance_ddof_0']:.6f}",
        "", "CONSTANT-VECTOR TEST",
        f"Population standard deviation = {constant_stats['population_standard_deviation_ddof_0']:.6f}",
        f"Correlation with quiz marks = {constant_corr}",
        "Correlation is undefined because the constant vector has zero standard deviation.",
        "", "OBSERVATIONS",
        "- The paired lists show a strong positive association in this synthetic sample.",
        "- Correlation indicates association; it does not establish causation.",
        "- Learning rate 0.1 reduces loss faster initially; both rates reach almost the same loss here.",
        "- The outlier changes the mean and variance substantially while the median remains unchanged.",
        "- Population variance uses ddof=0 (divide by n); sample variance uses ddof=1 (divide by n-1).",
        "", "DATA PROVENANCE",
        "Self-created synthetic eight-observation example; no external or personal data used.",
    ]
    (OUTPUT_DIR / "results.txt").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
