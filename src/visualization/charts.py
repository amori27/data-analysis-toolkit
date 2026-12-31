import logging
from pathlib import Path

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

logger = logging.getLogger(__name__)

COLORS = px.colors.qualitative.Set2
DARK_BG = "#ffffff"
LIGHT_TEXT = "#333333"


def _save_plot(fig, output_dir: Path, name: str):
    fig.update_layout(
        template="plotly_white",
        font={"family": "-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif", "size": 11, "color": "#333"},
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        margin={"l": 50, "r": 20, "t": 40, "b": 50},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "right", "x": 1, "font": {"size": 10}},
        hovermode="x unified",
        hoverlabel={"bgcolor": "#1a1a2e", "font": {"color": "#fff", "size": 11}},
    )
    fig.update_xaxes(gridcolor="#f0f0f0", zerolinecolor="#e0e0e0", title_font={"size": 10})
    fig.update_yaxes(gridcolor="#f0f0f0", zerolinecolor="#e0e0e0", title_font={"size": 10})
    html_path = output_dir / f"{name}.html"
    fig.write_html(str(html_path), include_plotlyjs="cdn", config={
        "displayModeBar": True,
        "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"],
        "displaylogo": False,
        "responsive": True,
    })
    logger.info(f"  Saved: {html_path}")


def plot_covid_monthly_trends(data: list[dict], output_dir: Path):
    locations = sorted({d["location"] for d in data})
    fig = go.Figure()

    for i, loc in enumerate(locations):
        loc_data = [d for d in data if d["location"] == loc]
        months = [d["month"] for d in loc_data]
        cases = [d["cases_moving_avg_3m"] for d in loc_data]
        fig.add_trace(go.Scatter(
            x=months, y=cases, mode="lines+markers",
            name=loc, line={"width": 2},
        ))

    fig.update_layout(
        title="COVID-19 Monthly Cases (3-Month Moving Average)",
        xaxis_title="Month", yaxis_title="Cases (3-Month Avg)",
        hovermode="x unified", height=500,
    )
    _save_plot(fig, output_dir, "covid_monthly_trends")


def plot_covid_top_countries(data: list[dict], output_dir: Path):
    data_sorted = sorted(data, key=lambda x: x["cases_per_100k"], reverse=True)

    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=("Cases per 100k Population", "Case Fatality Rate (%)"),
        horizontal_spacing=0.15,
    )

    fig.add_trace(go.Bar(
        x=[d["location"] for d in data_sorted],
        y=[d["cases_per_100k"] for d in data_sorted],
        marker_color=COLORS[0], name="Cases per 100k",
    ), row=1, col=1)

    fig.add_trace(go.Bar(
        x=[d["location"] for d in data_sorted],
        y=[d["cfr_pct"] for d in data_sorted],
        marker_color=COLORS[1], name="CFR %",
    ), row=1, col=2)

    fig.update_layout(
        title="COVID-19 Impact by Country (Top 20)",
        height=500, showlegend=False,
        xaxis_tickangle=-45, xaxis2_tickangle=-45,
    )
    _save_plot(fig, output_dir, "covid_top_countries")


def plot_covid_gdp(data: list[dict], output_dir: Path):
    continents = sorted({d["continent"] for d in data if d["continent"]})
    color_map = {c: COLORS[i % len(COLORS)] for i, c in enumerate(continents)}

    fig = go.Figure()
    for cont in continents:
        subset = [d for d in data if d["continent"] == cont]
        fig.add_trace(go.Scatter(
            x=[d["gdp_per_capita"] for d in subset],
            y=[d["cfr_pct"] for d in subset],
            mode="markers+text",
            text=[d["location"] for d in subset],
            textposition="top center",
            name=cont,
            marker={"size": 10, "color": color_map[cont], "opacity": 0.7},
            textfont={"size": 8},
        ))

    fig.update_layout(
        title="GDP per Capita vs COVID-19 Case Fatality Rate",
        xaxis_title="GDP per Capita (USD)",
        yaxis_title="Case Fatality Rate (%)",
        height=500, hovermode="closest",
    )
    _save_plot(fig, output_dir, "covid_gdp_correlation")


def plot_revenue_trends(data: list[dict], output_dir: Path):
    months = [d["month"] for d in data]
    revenue = [d["revenue"] for d in data]
    orders = [d["order_count"] for d in data]

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                        subplot_titles=("Monthly Revenue", "Order Count"),
                        vertical_spacing=0.1)

    fig.add_trace(go.Bar(x=months, y=revenue, marker_color=COLORS[0], name="Revenue"), row=1, col=1)
    fig.add_trace(go.Scatter(x=months, y=orders, mode="lines+markers",
                             marker_color=COLORS[1], name="Orders"), row=2, col=1)

    fig.update_layout(title="Revenue & Order Trends", height=550, showlegend=False)
    _save_plot(fig, output_dir, "revenue_trends")


def plot_top_products(data: list[dict], output_dir: Path, top_n: int = 10):
    top = data[:top_n]
    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=[d["product_name"][:25] + "..." if len(d["product_name"]) > 25 else d["product_name"] for d in top],
        y=[d["total_revenue"] for d in top],
        marker_color=COLORS[0], name="Revenue",
        text=[f"${d['total_revenue']:,.0f}" for d in top],
        textposition="outside",
    ))

    fig.update_layout(
        title=f"Top {top_n} Products by Revenue",
        xaxis_title="Product", yaxis_title="Revenue ($)",
        height=450, xaxis_tickangle=-45,
    )
    _save_plot(fig, output_dir, "top_products")


def plot_category_performance(data: list[dict], output_dir: Path):
    categories = [d["category"] for d in data]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=categories, y=[d["revenue"] for d in data],
        marker_color=COLORS[0], name="Revenue",
        text=[f"${d['revenue']:,.0f}" for d in data],
        textposition="outside",
    ))
    fig.add_trace(go.Scatter(
        x=categories, y=[d["margin_pct"] for d in data],
        mode="lines+markers", marker_color=COLORS[1], name="Margin %",
        yaxis="y2",
    ))

    fig.update_layout(
        title="Category Performance: Revenue vs Margin",
        xaxis_title="Category", yaxis_title="Revenue ($)",
        yaxis2={"title": "Margin %", "overlaying": "y", "side": "right"},
        height=450, legend={"orientation": "h", "y": 1.1},
    )
    _save_plot(fig, output_dir, "category_performance")


def plot_payment_methods(data: list[dict], output_dir: Path):
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=("Revenue by Payment Method", "Transaction Count"),
        specs=[[{"type": "pie"}, {"type": "domain"}]],
    )

    fig.add_trace(go.Pie(
        labels=[d["payment_method"] for d in data],
        values=[d["total_revenue"] for d in data],
        hole=0.3, marker={"colors": COLORS},
        textinfo="label+percent", name="Revenue",
    ), row=1, col=1)

    fig.add_trace(go.Pie(
        labels=[d["payment_method"] for d in data],
        values=[d["transaction_count"] for d in data],
        hole=0.3, marker={"colors": COLORS},
        textinfo="label+percent", name="Transactions",
    ), row=1, col=2)

    fig.update_layout(title="Payment Method Distribution", height=400)
    _save_plot(fig, output_dir, "payment_methods")


def plot_cohort_retention(data: list[dict], output_dir: Path):
    cohorts = sorted({d["cohort_month"] for d in data})
    periods = sorted({d["period"] for d in data if d["period"] is not None})

    pivot = {}
    for d in data:
        key = (d["cohort_month"], d["period"])
        pivot[key] = d["retention_pct"]

    z = []
    for c in cohorts:
        row = []
        for p in periods:
            row.append(pivot.get((c, p), None))
        z.append(row)

    fig = go.Figure(data=go.Heatmap(
        z=z, x=list(periods), y=list(cohorts),
        colorscale="Blues", texttemplate="%{z:.1f}%",
        textfont={"size": 9}, hoverongaps=False,
    ))

    fig.update_layout(
        title="Cohort Retention Analysis",
        xaxis_title="Period (months since first purchase)",
        yaxis_title="Cohort Month",
        height=400,
    )
    _save_plot(fig, output_dir, "cohort_retention")


def plot_rfm_segments(data: list[dict], output_dir: Path):
    segments = [d["rfm_segment"] for d in data]

    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=("Customers per Segment", "Avg Monetary Value",
                        "Avg Frequency", "Avg Recency (days)"),
        specs=[[{"type": "bar"}, {"type": "bar"}],
               [{"type": "bar"}, {"type": "bar"}]],
    )

    fig.add_trace(go.Bar(x=segments, y=[d["customer_count"] for d in data],
                         marker_color=COLORS[0]), row=1, col=1)
    fig.add_trace(go.Bar(x=segments, y=[d["avg_monetary"] for d in data],
                         marker_color=COLORS[1]), row=1, col=2)
    fig.add_trace(go.Bar(x=segments, y=[d["avg_frequency"] for d in data],
                         marker_color=COLORS[2]), row=2, col=1)
    fig.add_trace(go.Bar(x=segments, y=[d["avg_recency"] for d in data],
                         marker_color=COLORS[3]), row=2, col=2)

    fig.update_layout(title="RFM Customer Segmentation", height=550,
                      xaxis_tickangle=-30, xaxis2_tickangle=-30,
                      xaxis3_tickangle=-30, xaxis4_tickangle=-30,
                      showlegend=False)
    _save_plot(fig, output_dir, "rfm_segments")


def plot_country_distribution(data: list[dict], output_dir: Path):
    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=[d["country"] for d in data],
        y=[d["total_revenue"] for d in data],
        marker_color=COLORS[0], name="Revenue",
        text=[f"${d['total_revenue']:,.0f}" for d in data],
        textposition="outside",
    ))

    fig.update_layout(
        title="Revenue by Country",
        xaxis_title="Country", yaxis_title="Revenue ($)",
        height=450, xaxis_tickangle=-30,
    )
    _save_plot(fig, output_dir, "country_distribution")
