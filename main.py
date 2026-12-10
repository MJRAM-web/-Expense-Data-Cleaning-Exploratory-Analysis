from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


def clean_expenses(data: pd.DataFrame) -> pd.DataFrame:
    """Clean expense records using documented, reproducible rules."""
    required = {"date", "category", "amount", "description"}
    missing_columns = required - set(data.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {sorted(missing_columns)}")

    cleaned = data.copy()
    cleaned = cleaned.drop_duplicates()

    cleaned["category"] = cleaned["category"].astype("string").str.strip().str.title()
    cleaned["category"] = cleaned["category"].replace("", pd.NA)

    cleaned["amount"] = pd.to_numeric(cleaned["amount"], errors="coerce")
    finite_or_missing = cleaned["amount"].isna() | np.isfinite(cleaned["amount"])
    cleaned = cleaned.loc[finite_or_missing].copy()
    cleaned = cleaned.loc[cleaned["amount"].isna() | (cleaned["amount"] >= 0)].copy()

    if cleaned["amount"].notna().any():
        median_amount = cleaned["amount"].median()
    else:
        median_amount = 0.0
    cleaned["amount"] = cleaned["amount"].fillna(median_amount)
    cleaned["category"] = cleaned["category"].fillna("Uncategorized")

    parsed_dates = pd.to_datetime(cleaned["date"], errors="coerce")
    cleaned["date"] = parsed_dates.dt.strftime("%Y-%m-%d").fillna("Unknown")

    cleaned["description"] = cleaned["description"].fillna("No description").astype(str).str.strip()
    cleaned.loc[cleaned["description"] == "", "description"] = "No description"
    return cleaned.reset_index(drop=True)


def analyze_expenses(cleaned: pd.DataFrame) -> pd.DataFrame:
    """Return category totals sorted from highest to lowest."""
    return (
        cleaned.groupby("category", dropna=False)["amount"]
        .sum()
        .sort_values(ascending=False)
        .rename("total_expense")
        .reset_index()
    )


def create_category_chart(category_totals: pd.DataFrame, output_path: Path) -> None:
    """Create a labelled bar chart of total spending by category."""
    plt.figure(figsize=(9, 5))
    plt.bar(category_totals["category"], category_totals["total_expense"])
    plt.title("Total Expenses by Category")
    plt.xlabel("Expense Category")
    plt.ylabel("Total Expense (₹)")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(output_path, dpi=160)
    plt.close()


def main() -> None:
    original = pd.read_csv(BASE_DIR / "expenses.csv")
    cleaned = clean_expenses(original)
    totals = analyze_expenses(cleaned)

    cleaned.to_csv(BASE_DIR / "clean.csv", index=False)
    totals.to_csv(OUTPUT_DIR / "category_totals.csv", index=False)
    create_category_chart(totals, OUTPUT_DIR / "category_expenses.png")

    summary = [
        "EXPENSE DATA CLEANING & EXPLORATORY ANALYSIS",
        "=" * 52,
        f"Original record count: {len(original)}",
        f"Cleaned record count: {len(cleaned)}",
        f"Exact duplicate rows removed: {len(original) - len(original.drop_duplicates())}",
        f"Negative-amount rows removed: {int((pd.to_numeric(original['amount'], errors='coerce') < 0).sum())}",
        f"Missing amounts imputed: {int(original['amount'].isna().sum())}",
        f"Missing categories filled: {int(original['category'].isna().sum())}",
        "",
        "CATEGORY-WISE TOTALS",
        totals.to_string(index=False),
        "",
        f"Overall expense total: ₹{cleaned['amount'].sum():.2f}",
        f"Average expense: ₹{cleaned['amount'].mean():.2f}",
        f"Median expense: ₹{cleaned['amount'].median():.2f}",
        "",
        "OBSERVATIONS",
        "- Exact duplicate records are removed to avoid double counting.",
        "- Missing amounts are replaced with the median of valid amounts.",
        "- Missing categories are labelled 'Uncategorized'.",
        "- Negative amounts are excluded as invalid under this fictional dataset's rules.",
        "- A zero-amount record is retained as a valid boundary case.",
        "- Category totals describe this synthetic sample only; they do not represent real spending.",
    ]
    (OUTPUT_DIR / "analysis_report.txt").write_text("\n".join(summary), encoding="utf-8")
    print("\n".join(summary))
    print("\nGenerated clean.csv, category_totals.csv, category_expenses.png and analysis_report.txt")


if __name__ == "__main__":
    main()
