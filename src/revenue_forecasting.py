import csv
import math

from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from statistics import mean, linear_regression


ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    ROOT
    / "data/processed/tableau/mart_revenue_performance.csv"
)

OUTPUT_DIR = ROOT / "outputs/forecasting"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# Load historical revenue

history = []

with INPUT_FILE.open(
    encoding="utf-8", newline=""
) as file:

    for row in csv.DictReader(file):

        revenue = float(row["revenue_usd"])

        if not math.isfinite(revenue):
            raise ValueError("Invalid revenue value.")

        history.append({
            "date": date.fromisoformat(row["date"]),
            "revenue": revenue
        })

history.sort(key=lambda row: row["date"])

if len(history) != 92:
    raise ValueError("Expected 92 daily revenue records.")

for i in range(1, len(history)):

    if (
        history[i]["date"] - history[i - 1]["date"]
    ).days != 1:
        raise ValueError("Missing or duplicate dates.")


# Define forecast models

def forecast(model, data, horizon):

    values = [row["revenue"] for row in data]

    if model == "moving_average_7d":

        return [mean(values[-7:])] * horizon

    if model == "seasonal_naive":

        return [
            values[-7 + (i % 7)]
            for i in range(horizon)
        ]

    if model == "linear_trend_weekday":

        slope, intercept = linear_regression(
            range(len(values)), values
        )

        residuals = defaultdict(list)

        for i, row in enumerate(data):

            fitted = intercept + slope * i

            residuals[row["date"].weekday()].append(
                row["revenue"] - fitted
            )

        adjustments = {
            day: mean(errors)
            for day, errors in residuals.items()
        }

        predictions = []

        for i in range(horizon):

            future_date = (
                data[-1]["date"]
                + timedelta(days=i + 1)
            )

            trend = (
                intercept + slope * (len(data) + i)
            )

            prediction = (
                trend
                + adjustments.get(
                    future_date.weekday(), 0
                )
            )

            predictions.append(max(0, prediction))

        return predictions

    raise ValueError("Unknown model.")


# Model evaluation metrics

def evaluate(actual, predicted):

    errors = [
        a - p for a, p in zip(actual, predicted)
    ]

    mae = mean(abs(error) for error in errors)

    rmse = math.sqrt(
        mean(error ** 2 for error in errors)
    )

    denominator = sum(abs(a) for a in actual)

    wape = (
        sum(abs(error) for error in errors)
        / denominator * 100
    ) if denominator else None

    return {
        "mae": round(mae, 2),
        "rmse": round(rmse, 2),
        "wape_pct": round(wape, 2)
        if wape is not None else None
    }


# Chronological train, validation and test split

train = history[:-28]
validation = history[-28:-14]
test = history[-14:]

validation_actual = [
    row["revenue"] for row in validation
]

models = [
    "moving_average_7d",
    "seasonal_naive",
    "linear_trend_weekday"
]

evaluation = []

for model in models:

    predicted = forecast(
        model, train, len(validation)
    )

    metrics = evaluate(
        validation_actual, predicted
    )

    evaluation.append({
        "model": model,
        "dataset": "validation",
        **metrics
    })

# Select the model using validation MAE

best_model = min(
    evaluation,
    key=lambda row: row["mae"]
)["model"]

# Evaluate selected model on untouched test data

training_data = train + validation

test_actual = [
    row["revenue"] for row in test
]

test_predicted = forecast(
    best_model,
    training_data,
    len(test)
)

test_metrics = evaluate(
    test_actual, test_predicted
)

evaluation.append({
    "model": best_model,
    "dataset": "test",
    **test_metrics
})

# Seasonal baseline comparison

baseline_predicted = forecast(
    "seasonal_naive",
    training_data,
    len(test)
)

baseline_metrics = evaluate(
    test_actual, baseline_predicted
)

evaluation.append({
    "model": "seasonal_naive",
    "dataset": "test_baseline",
    **baseline_metrics
})

# Forecast 14 days beyond historical observation

future = forecast(
    best_model, history, 14
)

forecast_rows = []

for i, prediction in enumerate(future):

    forecast_date = (
        history[-1]["date"]
        + timedelta(days=i + 1)
    )

    forecast_rows.append({
        "date": forecast_date.isoformat(),
        "forecast_revenue_usd": round(prediction, 2),
        "model": best_model
    })


# Save CSV outputs

def save_csv(filename, rows):

    output_file = OUTPUT_DIR / filename

    with output_file.open("w", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=rows[0].keys()
        )

        writer.writeheader()
        writer.writerows(rows)


save_csv(
    "revenue_model_evaluation.csv",
    evaluation
)

save_csv(
    "revenue_forecast.csv",
    forecast_rows
)

holdout = []

for row, prediction, baseline in zip(
    test, test_predicted, baseline_predicted
):

    holdout.append({
        "date": row["date"].isoformat(),
        "actual_revenue_usd": row["revenue"],
        "predicted_revenue_usd": round(prediction, 2),
        "baseline_revenue_usd": round(baseline, 2)
    })

save_csv(
    "revenue_holdout.csv",
    holdout
)


# Display results

print("\nGROWTHIQ - REVENUE FORECASTING")
print("-" * 45)

print(f"Historical days: {len(history)}")

print(
    f"Historical revenue: "
    f"${sum(row['revenue'] for row in history):,.2f}"
)

print(f"Training days: {len(train)}")
print(f"Validation days: {len(validation)}")
print(f"Testing days: {len(test)}")

print("\nMODEL EVALUATION")

for result in evaluation:
    print(result)

print(f"\nSelected model: {best_model}")

print(f"Test MAE: ${test_metrics['mae']:,.2f}")

print(f"Test RMSE: ${test_metrics['rmse']:,.2f}")

print(f"Test WAPE: {test_metrics['wape_pct']}%")

print(
    f"14-day forecast revenue: "
    f"${sum(future):,.2f}"
)

print(f"\nResults saved in: {OUTPUT_DIR}")

print("Revenue forecasting completed successfully!")