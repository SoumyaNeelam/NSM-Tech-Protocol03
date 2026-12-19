# StockSense

### Predict Smarter. Stock Better. Waste Less.

**AI-Powered Retail Demand Forecasting & Inventory Optimization Platform**

StockSense is a data-driven retail inventory intelligence platform designed to help retailers make smarter inventory decisions. By combining historical sales analysis, machine learning-based demand forecasting and inventory optimization, StockSense aims to reduce stock-related inefficiencies and support better replenishment planning.

\<p align="center">
&#x20; \<img src="assets/stocksense-banner.png" alt="StockSense project banner" width="100%">
\</p>

\<p align="center">
&#x20; \<b>Demand Forecasting | Inventory Intelligence | Predictive Analytics\</b>
\</p>

## 🚀 Live Demo

- *Live Application:* [Launch StockSense](https://stocksense-nsm-tech.streamlit.app)
- *Demo Video:* [Watch Product Walkthrough](https://drive.google.com/file/d/1CHuhDbmobeNuNlHdGwhqMKyrKdvyRB03/view?usp=sharing)

---

## 1. The Problem

Retail inventory management involves a constant challenge: maintaining the right quantity of products at the right time.

Many retailers, particularly small and medium-sized businesses, face difficulties such as:

- **Overstocking:** Excess inventory increases storage costs and the risk of products expiring or becoming unsellable.
- **Understocking:** Insufficient inventory can result in missed sales opportunities and dissatisfied customers.
- **Uncertain Demand:** Sales fluctuate due to customer behaviour, weekdays, promotions and seasonal patterns.
- **Manual Decision-Making:** Relying on intuition and basic sales records makes accurate purchasing and replenishment decisions difficult.

Without reliable demand insights, retailers may struggle to balance product availability with inventory costs.

## 2. Our Solution

StockSense aims to transform traditional inventory management into a more informed, data-driven process.

The platform analyzes historical sales patterns, predicts future product demand and uses forecasting insights to support inventory planning.

Instead of relying only on current stock levels or manual estimates, retailers can use historical demand information to make better-informed decisions about what products may need replenishment.

Our goal is to make predictive inventory intelligence more accessible and practical for retail businesses.

## 3. Key Features

\<p align="center">
&#x20; \<img src="assets/demand-forecasting.png" width="46%" alt="Demand forecasting">
&#x20; \<img src="assets/inventory-monitoring.png" width="46%" alt="Inventory monitoring">
\</p>

\<p align="center">
&#x20; \<img src="assets/predictive-analytics.png" width="46%" alt="Predictive analytics">
&#x20; \<img src="assets/smart-replenishment.png" width="46%" alt="Smart replenishment">
\</p>

### Demand Forecasting

Analyzes historical product sales and generates future demand predictions using statistical and machine learning approaches.

### Inventory Monitoring

Helps track product stock information and inventory movements, including inward, outward and adjustment operations.

### Predictive Analytics

Compares forecasting approaches using evaluation metrics to identify the more suitable model for individual products.

### Inventory Optimization

Uses demand predictions and inventory information to support replenishment planning and identify products that may require restocking.

*Note: The final dashboard screenshots should demonstrate the features that are actually operational in the submitted prototype.*

## 4. How StockSense Works

\<p align="center">
&#x20; \<img src="assets/stocksense-workflow\.png" alt="StockSense end-to-end workflow" width="100%">
\</p>

StockSense follows a structured workflow:

**Step 1 — Data Collection**

Historical sales records and product information are provided to the platform.

**Step 2 — Data Processing**

Sales data is organized into product-wise time series to identify demand patterns and prepare the information for forecasting.

**Step 3 — Demand Forecasting**

The forecasting engine compares a 7-day Rolling Mean baseline with a Linear Regression model.

**Step 4 — Model Evaluation**

Both approaches are evaluated using chronological holdout data and three metrics: Mean Absolute Error (MAE), Root Mean Squared Error (RMSE) and Weighted Absolute Percentage Error (WAPE).

**Step 5 — Inventory Optimization**

The selected forecast is used alongside inventory information to support stock planning and replenishment decisions.

**Step 6 — Dashboard Insights**

The application presents inventory information, forecasting outputs and relevant insights to help users make informed decisions.

## 5. Technology Stack

| Technology   | Purpose                                |
| ------------ | -------------------------------------- |
| Python       | Core application and forecasting logic |
| Streamlit    | Interactive application interface      |
| Pandas       | Data processing and manipulation       |
| NumPy        | Numerical operations                   |
| Scikit-learn | Machine learning and regression        |
| SQLite       | Inventory data storage                 |
| Plotly       | Interactive data visualization         |
| Git & GitHub | Version control and collaboration      |

## 6. Demand Forecasting Engine

A key component of StockSense is its product-level demand forecasting engine.

The system currently compares two forecasting approaches:

### A. Rolling Mean

A baseline forecasting approach that uses the average sales from the previous seven days to estimate future demand.

### B. Linear Regression

A machine learning approach that uses historical time trends, weekday indicators, promotion information and holiday indicators to estimate demand.

### Model Selection

The system evaluates both models using a chronological holdout period and selects the model with the lower Mean Absolute Error (MAE) for each product.

After evaluation, the selected model is refitted using the complete available historical dataset before generating future predictions.

### Forecasting Configuration

| Parameter           | Value                              |
| ------------------- | ---------------------------------- |
| Products            | 12                                 |
| Historical period   | 180 consecutive days               |
| Total sales records | 2,160                              |
| Holdout period      | 28 days                            |
| Forecast horizon    | 30 days                            |
| Models compared     | Rolling Mean and Linear Regression |
| Evaluation metrics  | MAE, RMSE and WAPE                 |

## 7. Model Evaluation Results

The forecasting engine was tested independently across all 12 synthetic retail products.

The following table presents the selected model and its holdout evaluation metrics.

| Product | Selected Model    |    MAE |   RMSE |    WAPE |
| ------- | ----------------- | -----: | -----: | ------: |
| P001    | Rolling Mean      | 1.7500 | 2.2120 |  45.79% |
| P002    | Rolling Mean      | 1.4337 | 1.8281 |  63.72% |
| P003    | Rolling Mean      | 1.3367 | 1.7871 |  56.71% |
| P004    | Rolling Mean      | 1.1429 | 1.3665 |  64.00% |
| P005    | Linear Regression | 1.8230 | 2.2246 |  27.74% |
| P006    | Linear Regression | 1.8130 | 2.2858 |  49.77% |
| P007    | Linear Regression | 0.9925 | 1.2059 | 111.16% |
| P008    | Rolling Mean      | 2.0918 | 3.8079 |  44.37% |
| P009    | Linear Regression | 2.0367 | 2.4325 |  36.09% |
| P010    | Rolling Mean      | 0.9796 | 1.1249 |  68.57% |
| P011    | Linear Regression | 0.8281 | 1.0342 |  79.95% |
| P012    | Linear Regression | 1.0058 | 1.1680 |  85.34% |

### Evaluation Summary

- Rolling Mean was selected for 6 products.
- Linear Regression was selected for 6 products.
- Model selection is performed separately for each product.
- The evaluation uses chronological validation rather than a random train-test split.
- Forecast predictions are constrained to non-negative values.

**Understanding WAPE:** P007 has a WAPE above 100% because its actual holdout demand is very small. This illustrates why percentage-based error metrics should be interpreted alongside MAE and RMSE.

*These results are from a reproducible synthetic dataset and should not be interpreted as verified real-world retail performance.*

## 8. Prototype Screenshots

\<p align="center">   \<img src="assets/dashboard.png" width="90%" alt="StockSense main dashboard">   \<br>   \<i>StockSense dashboard\</i> \</p>

\<p align="center">   \<img src="assets/forecast-chart.png" width="90%" alt="Product demand forecasting chart">   \<br>   \<i>Product-level demand forecasting\</i> \</p>

\<p align="center">   \<img src="assets/inventory-dashboard.png" width="90%" alt="Inventory monitoring dashboard">   \<br>   \<i>Inventory monitoring and insights\</i> \</p>

\<p align="center">   \<img src="assets/replenishment.png" width="90%" alt="Inventory replenishment recommendations">   \<br>   \<i>Inventory replenishment insights\</i> \</p>

*Replace these image references with screenshots captured from the working prototype. Remove sections for screens that are not implemented.*

## 9. Project Structure

```text
StockSense/
│
├── app.py
├── database.py
├── optimizer.py
├── forecast.py
├── generate_data.py
│
├── data/
│   ├── products.csv
│   └── sales.csv
│
├── assets/
│   ├── stocksense-banner.png
│   ├── demand-forecasting.png
│   ├── inventory-monitoring.png
│   ├── predictive-analytics.png
│   ├── smart-replenishment.png
│   ├── stocksense-workflow.png
│   ├── dashboard.png
│   ├── forecast-chart.png
│   ├── inventory-dashboard.png
│   └── replenishment.png
│
├── requirements.txt
└── README.md
```



## 10. Installation and Setup

### Prerequisites

- Python 3.10 or later
- pip
- Git

### Step 1 — Clone the repository

```bash
git clone https://github.com/SoumyaNeelam/NSM-Tech-Protocol03.git
cd NSM-Tech-Protocol03
```

### Step 2 — Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows Git Bash:**

```bash
source .venv/Scripts/activate
```

**Linux/macOS:**

```bash
source .venv/bin/activate
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Launch the application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.



## 11. Future Scope

StockSense can be extended with additional capabilities:

- Integration with real-time retail sales and billing systems.
- Advanced forecasting models for seasonal and changing demand.
- Multi-store and multi-warehouse inventory management.
- Automated purchase-order generation.
- Supplier and delivery lead-time analysis.
- Alerts for potential stockouts and excess inventory.
- Cloud deployment and secure multi-user access.

## 12. Team

**Team NSM_Tech**

We collaborated to develop StockSense as a practical solution for smarter retail inventory management.

| Team Member   | Contribution                                                                         |
| ------------- | ------------------------------------------------------------------------------------ |
| Nomee Singh   | Synthetic data generation, demand forecasting, model evaluation and validation       |
| Soumya Singh  | Application development, database management, inventory optimization and integration |
| Muskan        | Stock Management, SQLite database                                                    |

## 13. Project Information

- **Project:** StockSense
- **Challenge:** PROTOCOL 03 — Hostile Takeover
- **Challenge ID:** CV-P03-025
- **Team ID:** NSM_Tech
- **Repository:** [NSM-Tech-Protocol03](https://github.com/SoumyaNeelam/NSM-Tech-Protocol03)

---

\<p align="center">
&#x20; \<b>StockSense — Turning Sales Data into Smarter Inventory Decisions.\</b>
\</p>

\<p align="center">
&#x20; Built with Python, data analytics and machine learning.
\</p>
