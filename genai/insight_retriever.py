from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
MARTS = ROOT / "data" / "processed" / "tableau"
OUTPUTS = ROOT / "outputs"


SOURCES = [
    (
        "Conversion Funnel",
        MARTS / "mart_conversion_funnel.csv",
        ["funnel", "conversion", "drop", "checkout", "cart"],
        "Full historical dataset; session-level funnel."
    ),
    (
        "Customer Retention",
        MARTS / "mart_customer_retention.csv",
        ["retention", "cohort", "churn", "returning"],
        "Full historical dataset; observed customer cohorts."
    ),
    (
        "Revenue Performance",
        MARTS / "mart_revenue_performance.csv",
        ["revenue", "sales", "purchase", "monetization"],
        "Full historical dataset; daily revenue."
    ),
    (
        "Traffic Acquisition",
        MARTS / "mart_traffic_acquisition.csv",
        ["traffic", "acquisition", "channel", "organic", "source"],
        "Full historical dataset; user acquisition."
    ),
    (
        "Device Performance",
        MARTS / "mart_device_performance.csv",
        ["device", "desktop", "mobile", "tablet"],
        "Full historical dataset; device-level metrics."
    ),
    (
        "Geographic Performance",
        MARTS / "mart_geographic_performance.csv",
        ["country", "geography", "region", "market"],
        "Full historical dataset; country-level metrics."
    ),
    (
        "Product Performance",
        MARTS / "mart_product_performance.csv",
        ["product", "category", "units", "bestseller"],
        "Top products only; tracking limitations apply."
    ),
    (
        "Product Data Quality",
        MARTS / "mart_product_data_quality.csv",
        ["tracking", "quality", "missing", "product"],
        "Historical event and item tracking quality."
    ),
    (
        "Feature Usage",
        OUTPUTS / "engagement" / "feature_usage.csv",
        ["engagement", "feature", "usage", "adoption"],
        "Historical user-level sample, not full population."
    ),
    (
        "Daily Engagement",
        OUTPUTS / "engagement" / "daily_engagement.csv",
        ["engagement", "dau", "wau", "mau", "stickiness"],
        "Historical user-level sample."
    ),
    (
        "Customer Segmentation",
        OUTPUTS / "segmentation" / "rfm_segments.csv",
        ["segment", "rfm", "customer", "loyal", "risk"],
        "RFM segmentation of sampled purchasing users."
    ),
    (
        "Funnel Diagnostics",
        OUTPUTS / "insights" / "funnel_diagnostics.csv",
        ["conversion", "drop", "desktop", "mobile", "diagnostic"],
        "Historical sample; associations, not proven causes."
    ),
    (
        "A/B Testing",
        OUTPUTS / "experiments" / "ab_test_results.csv",
        ["experiment", "a/b", "test", "uplift", "significance"],
        "Simulated experiment; not actual business uplift."
    ),
    (
        "Experiment Sample Size",
        OUTPUTS / "experiments" / "experiment_sample_size.csv",
        ["experiment", "sample size", "power", "mde", "test"],
        "Experiment planning assumptions."
    ),
    (
        "Revenue Forecast",
        OUTPUTS / "forecasting" / "revenue_forecast.csv",
        ["forecast", "prediction", "future"],
        "Historical forecast, not current revenue."
    ),
    (
        "Forecast Evaluation",
        OUTPUTS / "forecasting" / "revenue_model_evaluation.csv",
        ["forecast", "accuracy", "wape", "mae", "rmse"],
        "Historical model evaluation; forecast errors apply."
    ),
]


def prepare_evidence(title, df):

    if df.empty:
        return "No records available."

    if title == "Revenue Performance":

        total_revenue = df["revenue_usd"].sum()
        total_purchases = df["purchase_events"].sum()

        revenue_per_purchase = (
            total_revenue / total_purchases
            if total_purchases else 0
        )

        monthly = (
            df.groupby("revenue_month")["revenue_usd"]
            .sum()
            .reset_index()
        )

        return (
            f"Total revenue: ${total_revenue:,.2f}\n"
            f"Purchase events: {total_purchases:,}\n"
            f"Revenue per purchase event: "
            f"${revenue_per_purchase:,.2f}\n"
            f"Historical days: {len(df)}\n"
            f"Monthly revenue:\n"
            f"{monthly.to_csv(index=False)}"
        )

    if title == "Daily Engagement":

        return (
            f"Days analysed: {len(df)}\n"
            f"Average DAU: {df['dau'].mean():.2f}\n"
            f"Average stickiness: "
            f"{df['stickiness_pct'].mean():.2f}%\n"
        )

    return df.to_csv(index=False)


def retrieve_evidence(question, max_sources=4):

    question = question.lower().strip()
    matches = []

    for title, path, keywords, scope in SOURCES:

        score = sum(
            keyword in question
            for keyword in keywords
        )

        if score > 0 and path.exists():
            matches.append(
                (score, title, path, scope)
            )

    matches.sort(
        key=lambda item: item[0],
        reverse=True
    )

    evidence = []

    for _, title, path, scope in matches[:max_sources]:

        df = pd.read_csv(path)

        evidence.append({
            "source": title,
            "file": str(path.relative_to(ROOT)),
            "scope": scope,
            "content": prepare_evidence(title, df)
        })

    return evidence


if __name__ == "__main__":

    question = input(
        "Ask a GrowthIQ analytics question: "
    )

    results = retrieve_evidence(question)

    if not results:
        print("No relevant evidence found.")

    for i, result in enumerate(results, start=1):

        print(f"\n--- Source {i} ---")
        print(result["source"])
        print(result["scope"])
        print(result["content"])