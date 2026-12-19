
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from pathlib import Path
from database import (
    init_db,
    import_dataset,
    get_products,
    get_sales,
    get_movements,
    record_movement
)
from data_import import validate_data, make_preview_data
from optimizer import recommend_stock

try:
    from forecast import forecast_product
    FORECAST_READY = True
    FORECAST_ERROR = ""
except ImportError as e:
    FORECAST_READY = False
    FORECAST_ERROR = str(e)


st.set_page_config(
    page_title="StockSense",
    page_icon="📦",
    layout="wide"
)

st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        max-width: 1400px;
    }

    div[data-testid="stMetric"] {
        border: 1px solid rgba(100,130,115,0.2);
        border-radius: 12px;
        padding: 16px;
    }

    .hero {
        background: linear-gradient(110deg, #17352D, #28785B);
        padding: 24px;
        border-radius: 14px;
        color: white;
        margin-bottom: 22px;
    }

    .hero h1 {
        color: white;
        margin: 0;
        font-size: 2.2rem;
    }

    .hero p {
        color: #D2E8DC;
        margin: 5px 0 0;
    }
</style>
""", unsafe_allow_html=True)


BASE_DIR = Path(__file__).resolve().parent

init_db()

products = get_products()
sales = get_sales()


def header(title, subtitle):
    st.markdown(
        f"""
        <div class="hero">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def load_data(p, s):

    p, s = validate_data(p, s)

    import_dataset(p, s)

    st.session_state["notice"] = "Dataset imported successfully!"

    st.rerun()


def expiry_status(row):

    if row["current_stock"] == 0:
        return "No stock"

    expiry = pd.to_datetime(
        row["expiry_date"],
        errors="coerce"
    )

    if pd.isna(expiry):
        return "Not specified"

    today = pd.Timestamp.today().normalize()
    days = (expiry - today).days

    if days < 0:
        return "Expired"

    if days <= 7:
        return "Expiring within 7 days"

    return "Valid"


@st.cache_data(show_spinner=False)
def run_forecast(sales_df, product_id, horizon, promotion=False):

    future_promotions = [int(promotion)] * horizon

    return forecast_product(
        sales_df,
        product_id,
        horizon=horizon,
        future_promotions=future_promotions
    )


st.sidebar.title("📦 StockSense")
st.sidebar.caption("Retail Inventory Intelligence")

pages = [
    "Overview",
    "Import Data",
    "Inventory",
    "Demand Forecast",
    "Purchase Planner"
]

page = st.sidebar.radio(
    "Navigation",
    pages,
    index=1 if products.empty else 0
)

st.sidebar.divider()
st.sidebar.caption("Team NSM_Tech")
st.sidebar.caption("IIIT Manipur")
st.sidebar.caption("PROTOCOL 03 | CV-P03-025")

if FORECAST_READY:
    st.sidebar.success("Forecasting engine connected")
else:
    st.sidebar.info("Forecasting integration pending")

notice = st.session_state.pop("notice", None)

if notice:
    st.success(notice)


# -----------------------------------------
# PAGE 1: OVERVIEW
# -----------------------------------------

if page == "Overview":

    header(
        "Inventory Overview",
        "Monitor sales, stock levels and inventory risks."
    )

    if products.empty:
        st.info("Import a dataset to get started.")

    else:
        inventory_value = (
            products["current_stock"] * products["unit_cost"]
        ).sum()

        expiry_flags = products.apply(expiry_status, axis=1)

        expiry_alerts = expiry_flags.isin([
            "Expired", "Expiring within 7 days"
        ]).sum()

        a, b, c, d = st.columns(4)

        a.metric("Products", len(products))
        b.metric("Stock Units", int(products["current_stock"].sum()))
        c.metric("Inventory Value", f"₹{inventory_value:,.0f}")
        d.metric("Expiry Alerts", int(expiry_alerts))

        st.subheader("Historical Sales Trend")

        trend = (
            sales.groupby("date", as_index=False)["units_sold"]
            .sum()
        )

        fig = px.line(
            trend,
            x="date",
            y="units_sold",
            labels={
                "date": "Date",
                "units_sold": "Units sold"
            },
            color_discrete_sequence=["#25866C"]
        )

        st.plotly_chart(fig, width="stretch")

        left, right = st.columns(2)

        with left:
            st.subheader("Stock by Category")

            category_stock = products.groupby(
                "category", as_index=False
            )["current_stock"].sum()

            fig = px.bar(
                category_stock,
                x="category",
                y="current_stock",
                color_discrete_sequence=["#438779"]
            )

            st.plotly_chart(fig, width="stretch")

        with right:
            st.subheader("Expiry Monitoring")

            expiry_table = products[
                ["product_name", "current_stock", "expiry_date"]
            ].copy()

            expiry_table["expiry_status"] = expiry_flags

            st.dataframe(expiry_table, hide_index=True)


# -----------------------------------------
# PAGE 2: IMPORT DATA
# -----------------------------------------

elif page == "Import Data":

    header(
        "Data Import",
        "Load historical sales and product inventory."
    )

    st.info(
        "Use synthetic or permitted public datasets only. "
        "Importing replaces the existing inventory and movement history."
    )

    confirm = products.empty or st.checkbox(
        "I confirm that the existing dataset may be replaced."
    )

    sample_products = BASE_DIR / "data" / "products.csv"
    sample_sales = BASE_DIR / "data" / "sales.csv"

    st.subheader("Bundled Demo Dataset")

    if sample_products.exists() and sample_sales.exists():

        if st.button(
            "Load Full Synthetic Dataset",
            disabled=not confirm
        ):
            try:
                load_data(
                    pd.read_csv(sample_products),
                    pd.read_csv(sample_sales)
                )
            except Exception as e:
                st.error(str(e))

    else:
        st.caption("The full synthetic dataset is not available yet.")

    if st.button(
        "Load Small Synthetic Preview",
        disabled=not confirm
    ):
        try:
            p, s = make_preview_data()
            load_data(p, s)
        except Exception as e:
            st.error(str(e))

    st.divider()
    st.subheader("Upload Your Own CSV Files")

    product_file = st.file_uploader(
        "Product inventory CSV",
        type=["csv"],
        key="product_upload"
    )

    sales_file = st.file_uploader(
        "Historical sales CSV",
        type=["csv"],
        key="sales_upload"
    )

    if st.button(
        "Import CSV Dataset",
        disabled=not (confirm and product_file and sales_file)
    ):
        try:
            load_data(
                pd.read_csv(product_file),
                pd.read_csv(sales_file)
            )
        except Exception as e:
            st.error(str(e))

    with st.expander("Required CSV format"):
        st.code(
            "product_id,product_name,category,current_stock,"
            "lead_time_days,unit_cost,expiry_date\n"
            "P001,Rice 5kg,Groceries,25,3,250,",
            language="text"
        )

        st.code(
            "date,product_id,units_sold,promotion,holiday\n"
            "2026-12-18,P001,10,0,0",
            language="text"
        )

        st.caption(
            "Provide at least 60 consecutive daily sales observations "
            "per product. Expiry dates, promotion and holiday flags "
            "are optional."
        )


# -----------------------------------------
# PAGE 3: INVENTORY
# -----------------------------------------

elif page == "Inventory":

    header(
        "Inventory Management",
        "Maintain stock and track inventory movements."
    )

    if products.empty:

        st.info("Import a dataset first.")

    else:

        stock_table = products.copy()
        stock_table["expiry_status"] = products.apply(
            expiry_status, axis=1
        )

        search = st.text_input("Search products")

        if search:
            stock_table = stock_table[
                stock_table["product_name"].str.contains(
                    search,
                    case=False,
                    regex=False
                )
            ]

        st.dataframe(stock_table, hide_index=True)

        st.subheader("Record Stock Movement")

        product_names = dict(zip(
            products["product_id"],
            products["product_name"]
        ))

        product_id = st.selectbox(
            "Select product",
            list(product_names.keys()),
            format_func=lambda x: f"{x} — {product_names[x]}"
        )

        selected = products[
            products["product_id"] == product_id
        ].iloc[0]

        st.metric("Current Stock", int(selected["current_stock"]))

        with st.form("stock_movement_form"):

            movement_labels = {
                "IN": "Stock Inward",
                "OUT": "Stock Outward",
                "ADJUST": "Physical Stock Adjustment"
            }

            movement = st.selectbox(
                "Movement type",
                list(movement_labels.keys()),
                format_func=lambda x: movement_labels[x]
            )

            quantity = st.number_input(
                "Quantity",
                min_value=0,
                value=1,
                step=1
            )

            note = st.text_input("Transaction note")

            st.caption(
                "Adjustment sets the total stock to the entered "
                "physical count."
            )

            if st.form_submit_button("Save Stock Movement"):
                try:
                    new_stock = record_movement(
                        product_id,
                        movement,
                        quantity,
                        note
                    )

                    st.session_state["notice"] = (
                        f"Stock updated to {new_stock} units."
                    )

                    st.rerun()

                except Exception as e:
                    st.error(str(e))

        st.subheader("Stock Movement History")

        movements = get_movements()

        st.dataframe(movements, hide_index=True)

        st.download_button(
            "Download Movement History",
            movements.to_csv(index=False),
            "stock_movements.csv",
            "text/csv"
        )


# -----------------------------------------
# PAGE 4: DEMAND FORECAST
# -----------------------------------------

elif page == "Demand Forecast":

    header(
        "Demand Forecasting",
        "Predict future sales and compare model performance."
    )

    if products.empty:
        st.info("Import data first.")

    elif not FORECAST_READY:
        st.warning(
            "The forecasting module is currently being developed."
        )

    else:
        names = dict(zip(
            products["product_id"],
            products["product_name"]
        ))

        product_id = st.selectbox(
            "Select product",
            list(names.keys()),
            format_func=lambda x: names[x]
        )

        horizon = st.selectbox(
            "Forecast horizon",
            [7, 14, 30],
            index=2
        )

        promotion = st.checkbox(
            "Simulate an upcoming promotion throughout the forecast period"
        )

        try:
            result = run_forecast(
                sales, product_id, horizon, promotion
            )

            forecast = result["forecast"]

            a, b, c = st.columns(3)

            a.metric("Selected Model", result["selected_model"])

            b.metric(
                "Forecasted Total Demand",
                f"{forecast['predicted_units'].sum():.0f}"
            )

            c.metric(
                "Average Daily Demand",
                f"{forecast['predicted_units'].mean():.1f}"
            )

            history = sales[
                sales["product_id"] == product_id
            ].tail(30)

            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=history["date"],
                y=history["units_sold"],
                name="Historical Sales",
                line=dict(color="#25866C")
            ))

            fig.add_trace(go.Scatter(
                x=forecast["date"],
                y=forecast["predicted_units"],
                name="Future Forecast",
                line=dict(color="#D59B36", dash="dash")
            ))

            fig.update_layout(
                xaxis_title="Date",
                yaxis_title="Units"
            )

            st.plotly_chart(fig, width="stretch")

            st.subheader("Measured Model Performance")

            st.dataframe(
                result["metrics"].round(2),
                hide_index=True
            )

            st.caption(
                "MAE and RMSE are measured in sales units. "
                "WAPE is a percentage. Lower values are better."
            )

            st.subheader("Chronological Holdout Comparison")

            holdout_fig = px.line(
                result["holdout"],
                x="date",
                y=["actual", "baseline", "linear_regression"]
            )

            st.plotly_chart(holdout_fig, width="stretch")

            st.download_button(
                "Download Forecast",
                forecast.to_csv(index=False),
                f"{product_id}_forecast.csv",
                "text/csv"
            )

        except Exception as e:
            st.error(f"Forecasting failed: {e}")


# -----------------------------------------
# PAGE 5: PURCHASE PLANNER
# -----------------------------------------

elif page == "Purchase Planner":

    header(
        "Inventory & Purchase Planner",
        "Translate predicted demand into replenishment decisions."
    )

    if products.empty:
        st.info("Import a dataset first.")

    elif not FORECAST_READY:
        st.warning("Waiting for the forecasting module.")

    else:
        safety_days = st.slider(
            "Safety stock buffer (days)",
            min_value=0,
            max_value=7,
            value=1
        )

        recommendations = []
        errors = []

        with st.spinner("Calculating inventory recommendations..."):

            for _, product in products.iterrows():

                try:
                    result = run_forecast(
                        sales,
                        product["product_id"],
                        30
                    )

                    recommendation = recommend_stock(
                        int(product["current_stock"]),
                        int(product["lead_time_days"]),
                        result["forecast"]["predicted_units"].tolist(),
                        safety_days
                    )

                    recommendations.append({
                        "Product ID": product["product_id"],
                        "Product": product["product_name"],
                        "Current Stock": product["current_stock"],
                        "Lead Time": product["lead_time_days"],
                        "Daily Demand": recommendation["daily_demand"],
                        "Lead-time Demand": recommendation["lead_time_demand"],
                        "Safety Stock": recommendation["safety_stock"],
                        "Reorder Point": recommendation["reorder_point"],
                        "Purchase Quantity": recommendation[
                            "recommended_purchase"
                        ],
                        "Estimated Cost": (
                            recommendation["recommended_purchase"]
                            * product["unit_cost"]
                        ),
                        "Status": recommendation["status"],
                        "Expiry Alert": expiry_status(product)
                    })

                except Exception as e:
                    errors.append(f"{product['product_id']}: {e}")

        for error in errors:
            st.warning(error)

        plan = pd.DataFrame(recommendations)

        if not plan.empty:

            a, b, c = st.columns(3)

            a.metric(
                "Products to Restock",
                int((plan["Purchase Quantity"] > 0).sum())
            )

            b.metric(
                "Recommended Units",
                int(plan["Purchase Quantity"].sum())
            )

            c.metric(
                "Estimated Purchase Cost",
                f"₹{plan['Estimated Cost'].sum():,.0f}"
            )

            st.subheader("Recommended Inventory Actions")

            st.dataframe(plan, hide_index=True)

            st.caption(
                "Excess stock is defined as inventory exceeding "
                "twice the reorder point in this prototype."
            )

            st.subheader("Why is this quantity recommended?")

            selected_id = st.selectbox(
                "Select a recommendation",
                plan["Product ID"].tolist()
            )

            row = plan[
                plan["Product ID"] == selected_id
            ].iloc[0]

            st.write(
                f"Expected lead-time demand: "
                f"{row['Lead-time Demand']} units"
            )

            st.write(
                f"Safety stock: {row['Safety Stock']} units"
            )

            st.write(
                f"Reorder point: {row['Reorder Point']} units"
            )

            st.write(
                f"Current stock: {row['Current Stock']} units"
            )

            st.success(
                f"Recommended purchase: "
                f"{row['Purchase Quantity']} units"
            )

            st.warning(
                "Recommendations are decision support only. Review "
                "expiry alerts and usable stock before purchasing."
            )

            st.download_button(
                "Download Purchase Recommendations",
                plan[plan["Purchase Quantity"] > 0].to_csv(index=False),
                "purchase_recommendations.csv",
                "text/csv"
            )

            st.divider()
            st.subheader("Smart Replenishment Simulator")
            st.caption(
                "Test changes in customer demand and supplier delivery "
                "time without modifying actual inventory."
            )

            st.write(f"Simulating: **{row['Product']}**")

            col1, col2 = st.columns(2)

            demand_change = col1.slider(
                "Change in demand (%)",
                min_value=-50,
                max_value=100,
                value=0,
                step=10
            )

            simulated_lead = col2.slider(
                "Supplier lead time (days)",
                min_value=1,
                max_value=30,
                value=int(row["Lead Time"]),
                key=f"sim_lead_{selected_id}"
            )

            base_forecast = run_forecast(
                sales, selected_id, 30
            )["forecast"]["predicted_units"].tolist()

            simulated_forecast = [
                v * (1 + demand_change / 100)
                for v in base_forecast
            ]

            scenario = recommend_stock(
                int(row["Current Stock"]),
                simulated_lead,
                simulated_forecast,
                safety_days
            )

            comparison = pd.DataFrame({
                "Parameter": [
                    "Supplier lead time",
                    "Lead-time demand",
                    "Safety stock",
                    "Reorder point",
                    "Recommended purchase",
                    "Inventory status"
                ],
                "Current Plan": [
                    str(row["Lead Time"]),
                    str(row["Lead-time Demand"]),
                    str(row["Safety Stock"]),
                    str(row["Reorder Point"]),
                    str(row["Purchase Quantity"]),
                    row["Status"]
                ],
                "Simulated Plan": [
                    str(simulated_lead),
                    str(scenario["lead_time_demand"]),
                    str(scenario["safety_stock"]),
                    str(scenario["reorder_point"]),
                    str(scenario["recommended_purchase"]),
                    scenario["status"]
                ]
            })

            st.dataframe(comparison, hide_index=True)

            difference = (
                scenario["recommended_purchase"]
                - int(row["Purchase Quantity"])
            )

            a, b, c = st.columns(3)

            a.metric(
                "Simulated Purchase",
                f"{scenario['recommended_purchase']} units",
                delta=f"{difference:+d} units",
                delta_color="off"
            )

            b.metric(
                "New Reorder Point",
                scenario["reorder_point"]
            )

            c.metric(
                "Inventory Status",
                scenario["status"]
            )

            st.info(
                "This is a hypothetical planning scenario. "
                "No inventory or purchase records have been changed."
            )

st.divider()

st.caption(
    "StockSense | Team NSM_Tech | Decision-support prototype. "
    "No automatic purchase transactions."
)
