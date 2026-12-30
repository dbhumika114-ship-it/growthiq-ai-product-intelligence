"""GrowthIQ | Interactive product analytics and local AI assistant."""
from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
import requests
import streamlit as st


st.set_page_config(page_title="GrowthIQ | Product Intelligence", page_icon="📊", layout="wide")

ROOT = Path(__file__).resolve().parents[1]
MARTS = ROOT / "data" / "processed" / "tableau"
OUTPUTS = ROOT / "outputs"
DOCS = ROOT / "docs"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

PAGES = [
    "Executive Overview",
    "Conversion Funnel",
    "Customer Retention",
    "User Engagement",
    "Customer Segmentation",
    "Acquisition and Products",
    "A/B Testing",
    "Revenue Forecasting",
    "Product Strategy",
    "AI Insights Assistant",
]

st.sidebar.title("GrowthIQ")
page = st.sidebar.radio("Navigation", PAGES)
st.sidebar.divider()
st.sidebar.caption("Historical GA4 e-commerce data · Nov 2020–Jan 2021")
if st.sidebar.button("Refresh data"):
    st.cache_data.clear()
    st.rerun()


@st.cache_data
def cached_csv(path, modified):
    return pd.read_csv(path)


def load_csv(path, required=()):
    """Return an empty frame with a helpful message if a source is unavailable."""
    if not path.is_file():
        st.warning(f"Missing file: {path.relative_to(ROOT)}")
        return pd.DataFrame()
    try:
        frame = cached_csv(str(path), path.stat().st_mtime_ns).copy()
        frame.columns = frame.columns.str.strip().str.lower().str.replace(" ", "_")
        missing = set(required) - set(frame.columns)
        if missing:
            st.warning(f"{path.name}: missing columns {', '.join(sorted(missing))}.")
            return pd.DataFrame()
        if frame.empty:
            st.info(f"No records in {path.name}.")
        return frame
    except (OSError, ValueError, pd.errors.ParserError) as exc:
        st.error(f"Could not read {path.name}: {exc}")
        return pd.DataFrame()


def numeric(frame, columns):
    for name in columns:
        if name in frame:
            frame[name] = pd.to_numeric(frame[name], errors="coerce")
    return frame


def dates(values):
    strings = values.astype("string").str.strip()
    out = pd.to_datetime(strings, errors="coerce")
    compact = strings.str.fullmatch(r"\d{8}").fillna(False)
    out.loc[compact] = pd.to_datetime(strings.loc[compact], format="%Y%m%d", errors="coerce")
    return out


def money(value):
    return f"${value:,.2f}" if pd.notna(value) else "N/A"


def percent(value):
    return f"{value:,.2f}%" if pd.notna(value) else "N/A"


def count(value):
    return f"{value:,.0f}" if pd.notna(value) else "N/A"


def show_table(frame, columns=None):
    if columns:
        columns = [column for column in columns if column in frame]
        frame = frame[columns]
    st.dataframe(frame, use_container_width=True, hide_index=True)


def plot(fig):
    fig.update_layout(template="plotly_white", margin=dict(l=15, r=15, t=60, b=20))
    st.plotly_chart(fig, use_container_width=True)


def revenue_overview():
    st.title("Executive Overview")
    st.caption("Full historical dataset. Use the date range to filter this page.")
    df = load_csv(MARTS / "mart_revenue_performance.csv",
                  ("date", "revenue_usd", "purchase_events", "total_events"))
    if df.empty:
        return
    df = numeric(df, ["revenue_usd", "purchase_events", "total_events"])
    df["date"] = dates(df["date"])
    df = df.dropna(subset=["date"]).sort_values("date")
    if df.empty:
        st.warning("No recognised dates in the revenue mart.")
        return
    start, end = df["date"].min().date(), df["date"].max().date()
    selected = st.date_input("Date range", (start, end), min_value=start, max_value=end)
    if isinstance(selected, (tuple, list)) and len(selected) == 2:
        df = df[df["date"].between(pd.Timestamp(selected[0]), pd.Timestamp(selected[1]))]
    else:
        st.info("Select both the start and end dates.")
        return
    if df.empty:
        st.info("No records in this date range.")
        return
    revenue = df["revenue_usd"].sum()
    purchases = df["purchase_events"].sum()
    events = df["total_events"].sum()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Revenue (USD)", money(revenue))
    c2.metric("Purchase events", count(purchases))
    c3.metric("Total events", count(events))
    c4.metric("Revenue per purchase event", money(revenue / purchases) if purchases else "N/A")
    st.caption("Purchase events are not necessarily distinct orders; daily unique users are not additive.")
    plot(px.line(df, x="date", y="revenue_usd", title="Daily revenue",
                 labels={"date": "Date", "revenue_usd": "Revenue (USD)"}))
    monthly = df.assign(month=df["date"].dt.strftime("%Y-%m")).groupby("month", as_index=False)["revenue_usd"].sum()
    plot(px.bar(monthly, x="month", y="revenue_usd", title="Revenue by month",
                labels={"month": "Month", "revenue_usd": "Revenue (USD)"}))
    show_table(df)


def conversion_funnel():
    st.title("Conversion Funnel")
    st.caption("Full historical dataset · Strict sequential session-level funnel.")
    df = load_csv(MARTS / "mart_conversion_funnel.csv", ("stage_order", "funnel_stage", "session_count"))
    if not df.empty:
        df = numeric(df, ["stage_order", "session_count"]).sort_values("stage_order")
        df = df.dropna(subset=["session_count"])
        if not df.empty:
            first = df["session_count"].iloc[0]
            last = df["session_count"].iloc[-1]
            df["stage_conversion_pct"] = df["session_count"] / df["session_count"].shift(1).replace(0, float("nan")) * 100
            df["stage_dropoff_pct"] = 100 - df["stage_conversion_pct"]
            df["overall_conversion_pct"] = df["session_count"] / first * 100 if first else float("nan")
            a, b, c = st.columns(3)
            a.metric("Starting sessions", count(first))
            b.metric("Final-stage sessions", count(last))
            c.metric("Overall funnel conversion", percent(last / first * 100) if first else "N/A")
            plot(px.funnel(df, x="session_count", y="funnel_stage", title="Sessions by funnel stage",
                           labels={"session_count": "Sessions", "funnel_stage": "Stage"}))
            plot(px.bar(df.iloc[1:], x="funnel_stage", y="stage_dropoff_pct", title="Drop-off from previous stage (%)"))
            show_table(df, ["stage_order", "funnel_stage", "session_count",
                            "stage_conversion_pct", "stage_dropoff_pct", "overall_conversion_pct"])
    st.subheader("Sampled funnel diagnostics")
    st.caption("Conversion here means a view followed by add-to-cart within the same session, not a purchase. Segment differences are not causal effects.")
    diag = load_csv(OUTPUTS / "insights" / "funnel_diagnostics.csv",
                    ("dimension", "segment", "conversion_rate_pct"))
    if not diag.empty:
        diag = numeric(diag, ["conversion_rate_pct", "eligible_sessions", "dropped_sessions"])
        dims = sorted(diag["dimension"].dropna().unique())
        if dims:
            dim = st.selectbox("Diagnostic dimension", dims)
            selected = diag[diag["dimension"] == dim].copy()
            if not selected.empty:
                plot(px.bar(selected.sort_values("conversion_rate_pct", ascending=False),
                            x="segment", y="conversion_rate_pct", title="Sampled view-to-cart conversion (%)"))
                show_table(selected)
                st.caption("Original acquisition source is not session-level attribution. Small segments may be unreliable.")


def customer_retention():
    st.title("Customer Retention")
    st.caption("Full dataset · First observed monthly cohorts; unobserved future months are not zero retention.")
    df = load_csv(MARTS / "mart_customer_retention.csv", ("cohort_month", "month_number", "retention_rate_pct"))
    if df.empty:
        return
    df = numeric(df, ["month_number", "retention_rate_pct", "cohort_size", "active_users"])
    cohort = "cohort_label" if "cohort_label" in df else "cohort_month"
    df[cohort] = df[cohort].astype(str)
    df = df.sort_values(["cohort_month", "month_number"])
    heat = df.pivot_table(index=cohort, columns="month_number", values="retention_rate_pct", aggfunc="first", sort=True)
    if not heat.empty:
        plot(px.imshow(heat, text_auto=".2f", aspect="auto", zmin=0, zmax=100,
                       color_continuous_scale="Blues", title="Monthly cohort retention (%)",
                       labels={"x": "Months since first observed", "y": "Cohort", "color": "Retention %"}))
        plot(px.line(df, x="month_number", y="retention_rate_pct", color=cohort,
                     markers=True, title="Retention curves"))
    show_table(df)


def user_engagement():
    st.title("User Engagement")
    st.caption("Historical user-level sample; active users have at least one recorded event.")
    daily = load_csv(OUTPUTS / "engagement" / "daily_engagement.csv", ("date", "dau"))
    if not daily.empty:
        daily = numeric(daily, ["dau", "wau_rolling_7d", "mau_rolling_30d", "stickiness_pct", "events_per_user"])
        daily["date"] = dates(daily["date"])
        daily = daily.dropna(subset=["date"]).sort_values("date")
        if not daily.empty:
            a, b, c = st.columns(3)
            a.metric("Average DAU", f"{daily['dau'].mean():,.2f}")
            b.metric("Average stickiness", percent(daily["stickiness_pct"].mean()) if "stickiness_pct" in daily else "N/A")
            c.metric("Observed days", count(len(daily)))
            users = [x for x in ["dau", "wau_rolling_7d", "mau_rolling_30d"] if x in daily]
            plot(px.line(daily, x="date", y=users, title="Sampled active users"))
            if "stickiness_pct" in daily:
                plot(px.line(daily, x="date", y="stickiness_pct", title="DAU / rolling MAU (%)"))
            show_table(daily)
    st.subheader("Event adoption")
    features = load_csv(OUTPUTS / "engagement" / "feature_usage.csv", ("event_name", "user_adoption_pct"))
    if not features.empty:
        features = numeric(features, ["user_adoption_pct"])
        ordered = features.sort_values("user_adoption_pct", ascending=False)
        plot(px.bar(ordered.head(15), x="user_adoption_pct", y="event_name", orientation="h",
                    title="Top 15 event types by sampled user adoption (%)"))
        show_table(ordered)
        st.caption("An event is a proxy for feature usage, not necessarily a distinct product feature.")


def customer_segmentation():
    st.title("Customer Segmentation")
    st.caption("RFM segmentation of sampled purchasing users. Recency and frequency thresholds are heuristic, not churn predictions.")
    df = load_csv(OUTPUTS / "segmentation" / "rfm_segments.csv", ("customer_segment", "customers", "revenue_usd"))
    if df.empty:
        return
    df = numeric(df, ["customers", "revenue_usd", "revenue_share_pct", "customer_share_pct"])
    a, b, c = st.columns(3)
    a.metric("Sampled purchasing users", count(df["customers"].sum()))
    b.metric("Sampled revenue", money(df["revenue_usd"].sum()))
    c.metric("Segments", count(df["customer_segment"].nunique()))
    plot(px.bar(df.sort_values("revenue_usd"), x="revenue_usd", y="customer_segment", orientation="h",
                title="Revenue by customer segment (USD)"))
    plot(px.bar(df.sort_values("customers"), x="customers", y="customer_segment", orientation="h",
                title="Customers by segment"))
    show_table(df)


def acquisition_products():
    st.title("Acquisition and Products")
    choice = st.selectbox("Analysis", ["Traffic Acquisition", "Device Performance",
                                     "Geographic Performance", "Product Performance", "Product Data Quality"])
    specs = {
        "Traffic Acquisition": ("mart_traffic_acquisition.csv", "acquisition_source"),
        "Device Performance": ("mart_device_performance.csv", "device_category"),
        "Geographic Performance": ("mart_geographic_performance.csv", "country"),
        "Product Performance": ("mart_product_performance.csv", "product_name"),
        "Product Data Quality": ("mart_product_data_quality.csv", "event_name"),
    }
    filename, group_col = specs[choice]
    df = load_csv(MARTS / filename, (group_col,))
    if df.empty:
        return
    if choice == "Traffic Acquisition" and "acquisition_medium" in df:
        df["source_medium"] = df[group_col].fillna("(unknown)").astype(str) + " / " + df["acquisition_medium"].fillna("(unknown)").astype(str)
        group_col = "source_medium"
        st.caption("Original user acquisition; this is not session-level marketing attribution.")
    elif choice == "Product Performance":
        st.caption("Export contains top products only. Missing item identifiers limit product-level funnel comparisons.")
    elif choice == "Product Data Quality":
        st.caption("Tracking completeness can affect measured product conversion.")
    else:
        st.caption("Users may appear in multiple categories; unique counts are not necessarily additive.")
    options = [col for col in ["revenue_usd", "total_users", "unique_users", "purchase_events", "purchasing_users",
                              "user_conversion_rate_pct", "units_sold", "product_views", "cart_additions",
                              "item_coverage_pct", "missing_item_pct", "valid_product_id_pct"] if col in df]
    if options:
        metric = st.selectbox("Metric", options, format_func=lambda x: x.replace("_", " ").title())
        df = numeric(df, [metric])
        ordered = df.sort_values(metric, ascending=False)
        plot(px.bar(ordered.head(20).sort_values(metric), x=metric, y=group_col, orientation="h",
                    title=f"{metric.replace('_', ' ').title()} by {group_col.replace('_', ' ')}"))
    show_table(df)


def ab_testing():
    st.title("A/B Testing")
    st.warning("SIMULATED EXPERIMENT · The observed uplift is illustrative, not measured business impact.")
    df = load_csv(OUTPUTS / "experiments" / "ab_test_results.csv",
                  ("control_conversion_rate_pct", "treatment_conversion_rate_pct", "absolute_uplift_pp"))
    if not df.empty:
        df = numeric(df, ["control_conversion_rate_pct", "treatment_conversion_rate_pct", "absolute_uplift_pp",
                          "relative_uplift_pct", "p_value", "ci_lower_pp", "ci_upper_pp"])
        row = df.iloc[0]
        a, b, c = st.columns(3)
        a.metric("Control conversion", percent(row["control_conversion_rate_pct"]))
        b.metric("Treatment conversion", percent(row["treatment_conversion_rate_pct"]))
        c.metric("Absolute uplift", f"{row['absolute_uplift_pp']:.2f} pp")
        comparison = pd.DataFrame({"group": ["Control", "Treatment"],
                                   "conversion_pct": [row["control_conversion_rate_pct"], row["treatment_conversion_rate_pct"]]})
        plot(px.bar(comparison, x="group", y="conversion_pct", title="Simulated conversion rates (%)"))
        if "p_value" in row:
            st.write(f"p-value: {row['p_value']:.6f}")
        if "ci_lower_pp" in row and "ci_upper_pp" in row:
            st.write(f"95% confidence interval for uplift: {row['ci_lower_pp']:.2f} to {row['ci_upper_pp']:.2f} percentage points.")
        show_table(df)
    st.subheader("Experiment sample size")
    size = load_csv(OUTPUTS / "experiments" / "experiment_sample_size.csv")
    if not size.empty:
        show_table(size)
    st.caption("Validate the proposed hypothesis with a real randomised experiment before rollout.")


def revenue_forecasting():
    st.title("Revenue Forecasting")
    st.caption("Historical forecast following January 2021; this is not a current prediction.")
    evaluation = load_csv(OUTPUTS / "forecasting" / "revenue_model_evaluation.csv", ("model", "dataset", "wape_pct"))
    if not evaluation.empty:
        evaluation = numeric(evaluation, ["wape_pct", "mae", "rmse"])
        test = evaluation[evaluation["dataset"].astype(str).str.lower().eq("test")]
        if not test.empty:
            a, b, c = st.columns(3)
            a.metric("Selected model", str(test.iloc[0]["model"]))
            b.metric("Holdout WAPE", percent(test.iloc[0]["wape_pct"]))
            c.metric("Holdout MAE", money(test.iloc[0]["mae"]) if "mae" in test else "N/A")
            if pd.notna(test.iloc[0]["wape_pct"]) and test.iloc[0]["wape_pct"] > 50:
                st.warning("High holdout error: this forecast should not be relied on for business planning.")
        plot(px.bar(evaluation, x="model", y="wape_pct", color="dataset", barmode="group",
                    title="Model evaluation: WAPE (%)"))
        show_table(evaluation)
    holdout = load_csv(OUTPUTS / "forecasting" / "revenue_holdout.csv",
                       ("date", "actual_revenue_usd", "predicted_revenue_usd"))
    if not holdout.empty:
        measures = [x for x in ["actual_revenue_usd", "predicted_revenue_usd", "baseline_revenue_usd"] if x in holdout]
        holdout = numeric(holdout, measures)
        holdout["date"] = dates(holdout["date"])
        plot(px.line(holdout.sort_values("date"), x="date", y=measures, markers=True, title="Holdout predictions vs actual revenue"))
        show_table(holdout)
    forecast = load_csv(OUTPUTS / "forecasting" / "revenue_forecast.csv", ("date", "forecast_revenue_usd"))
    if not forecast.empty:
        forecast = numeric(forecast, ["forecast_revenue_usd"])
        forecast["date"] = dates(forecast["date"])
        st.metric("Forecast period total", money(forecast["forecast_revenue_usd"].sum()))
        plot(px.line(forecast.sort_values("date"), x="date", y="forecast_revenue_usd", markers=True,
                     title="Historical 14-day forecast (USD)"))
        show_table(forecast)
    st.caption("The selected model is evaluated against a baseline; small historical windows and high test error limit reliability.")


def product_strategy():
    st.title("Product Strategy")
    path = DOCS / "product_strategy_recommendations.md"
    if path.exists():
        st.markdown(path.read_text(encoding="utf-8"))
    else:
        st.warning("Product strategy document not found.")


def ai_assistant():
    st.title("AI Insights Assistant")
    st.caption("Evidence-grounded answers from local Ollama and GrowthIQ analytics outputs. Each question is answered independently.")
    st.info("Historical data: Nov 2020–Jan 2021. Sampled analyses and simulated experiments must be interpreted separately.")
    try:
        from genai.insight_engine import generate_insight
    except ImportError as exc:
        st.error(f"AI module unavailable: {exc}. Confirm genai/insight_engine.py and genai/insight_retriever.py are present.")
        return

    with st.expander("Example questions"):
        st.markdown(
            "- Where are customers dropping off in the conversion funnel?\n"
            "- Compare desktop and mobile view-to-cart conversion.\n"
            "- Which RFM customer segment contributes the most revenue?\n"
            "- What were the simulated A/B testing results?\n"
            "- How reliable is the historical revenue forecast?"
        )

    evaluation = OUTPUTS / "genai" / "llm_evaluation.csv"
    if evaluation.exists():
        with st.expander("Automated AI evaluation results"):
            checks = load_csv(evaluation, ("status",))
            if not checks.empty:
                passed = checks["status"].eq("PASS").sum()
                st.metric("Automated test pass rate", percent(passed / len(checks) * 100))
                show_table(checks, ["test_id", "category", "metric_check", "retrieval_check", "citation_check", "status", "human_review"])
                st.caption("These checks are not a comprehensive measure of factual accuracy. Human review is still required.")

    history_key = "growthiq_chat_history"
    if history_key not in st.session_state:
        st.session_state[history_key] = []
    if st.button("Clear conversation"):
        st.session_state[history_key] = []

    def render(message):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("model"):
                st.caption(f"Model: {message['model']}")
            if message.get("sources"):
                with st.expander("Retrieved data sources"):
                    for source in message["sources"]:
                        st.markdown(f"**[{source['id']}] {source['source']}**")
                        st.caption(source["scope"])
                        st.code(source["file"], language="text")

    for message in st.session_state[history_key]:
        render(message)

    question = st.chat_input("Ask a product analytics question...", max_chars=500)
    if question and question.strip():
        user_message = {"role": "user", "content": question}
        st.session_state[history_key].append(user_message)
        render(user_message)
        try:
            with st.spinner("Analysing GrowthIQ data..."):
                result = generate_insight(question)
            content = result.get("answer", "").strip()
            if not content:
                st.warning("The model returned an empty answer. Try again with a more specific question.")
                return
            reply = {"role": "assistant", "content": content,
                     "sources": result.get("sources", []), "model": result.get("model")}
            st.session_state[history_key].append(reply)
            render(reply)
        except requests.exceptions.ConnectionError:
            st.error("Local Ollama is unavailable. Open Ollama on your Mac or run the app locally. A hosted dashboard cannot use your Mac's localhost.")
        except requests.exceptions.Timeout:
            st.error("The local model took too long. Try a shorter question.")
        except Exception as exc:
            st.error(f"Unable to generate an insight: {exc}")


# Dispatch each page through its own function to avoid nested elif indentation errors.
PAGE_HANDLERS = {
    "Executive Overview": revenue_overview,
    "Conversion Funnel": conversion_funnel,
    "Customer Retention": customer_retention,
    "User Engagement": user_engagement,
    "Customer Segmentation": customer_segmentation,
    "Acquisition and Products": acquisition_products,
    "A/B Testing": ab_testing,
    "Revenue Forecasting": revenue_forecasting,
    "Product Strategy": product_strategy,
    "AI Insights Assistant": ai_assistant,
}

PAGE_HANDLERS[page]()
