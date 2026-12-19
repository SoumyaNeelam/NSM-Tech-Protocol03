"""Validated product demand forecasting with chronological model evaluation."""

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error


_REQUIRED = {"date", "product_id", "units_sold", "promotion", "holiday"}
_HOLDOUT_DAYS = 28
_MIN_EVALUATION_DAYS = 60


def _validated_series(sales_df, product_id):
    """Validate the sales table and return the selected product's sorted series."""
    if not isinstance(sales_df, pd.DataFrame):
        raise TypeError("sales_df must be a pandas DataFrame.")
    missing = _REQUIRED - set(sales_df.columns)
    if missing:
        raise ValueError(f"sales_df is missing required columns: {', '.join(sorted(missing))}.")
    if sales_df[list(_REQUIRED)].isna().any().any():
        raise ValueError("Required sales columns cannot contain missing values.")
    frame = sales_df.copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="raise")
    for col in ("units_sold", "promotion", "holiday"):
        values = pd.to_numeric(frame[col], errors="raise")
        if not np.isfinite(values).all() or (values < 0).any() or not np.equal(values, np.floor(values)).all():
            raise ValueError(f"{col} must contain nonnegative integers.")
        frame[col] = values.astype(int)
    for col in ("promotion", "holiday"):
        if not frame[col].isin([0, 1]).all():
            raise ValueError(f"{col} must contain only binary flags 0 or 1.")
    frame = frame.loc[frame["product_id"] == product_id].copy()
    if frame.empty:
        raise ValueError(f"No sales observations found for product_id {product_id!r}.")
    frame.sort_values("date", inplace=True)
    if frame["date"].duplicated().any():
        raise ValueError(f"Product {product_id!r} has duplicate daily observations.")
    expected = pd.date_range(frame["date"].iloc[0], frame["date"].iloc[-1], freq="D")
    if not frame["date"].reset_index(drop=True).equals(pd.Series(expected, name="date")):
        raise ValueError(f"Product {product_id!r} has missing daily observations.")
    if len(frame) < _MIN_EVALUATION_DAYS:
        raise ValueError(f"At least {_MIN_EVALUATION_DAYS} consecutive observations are required; found {len(frame)}.")
    return frame.reset_index(drop=True)


def _features(dates, promotions, holidays, origin):
    """Build identically encoded trend, weekday and event features."""
    dates = pd.DatetimeIndex(dates)
    frame = pd.DataFrame({"trend": (dates - origin).days.astype(float),
                          "promotion": np.asarray(promotions, dtype=int),
                          "holiday": np.asarray(holidays, dtype=int)})
    weekdays = pd.Categorical(dates.dayofweek, categories=range(7))
    indicators = pd.get_dummies(weekdays, prefix="weekday", dtype=int)
    indicators.index = frame.index
    return pd.concat([frame, indicators], axis=1)


def _flags(values, horizon, name):
    if values is None:
        return np.zeros(horizon, dtype=int)
    if isinstance(values, (str, bytes)):
        raise ValueError(f"{name} must be a sequence of {horizon} binary flags.")
    try:
        flags = np.asarray(values)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a sequence of {horizon} binary flags.") from exc
    if flags.ndim != 1 or len(flags) != horizon:
        raise ValueError(f"{name} must contain exactly {horizon} binary flags.")
    try:
        numeric = flags.astype(float)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must contain only binary flags 0 or 1.") from exc
    if not np.isfinite(numeric).all() or not np.isin(numeric, [0, 1]).all():
        raise ValueError(f"{name} must contain only binary flags 0 or 1.")
    return numeric.astype(int)


def _metrics(actual, predicted):
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    total = actual.sum()
    wape = float(np.abs(actual - predicted).sum() / total * 100) if total else np.nan
    return (float(mean_absolute_error(actual, predicted)),
            float(np.sqrt(mean_squared_error(actual, predicted))), wape)


def forecast_product(sales_df, product_id, horizon=30, future_promotions=None, future_holidays=None):
    """Evaluate two models chronologically, then forecast a product's daily demand.

    Returns exactly ``selected_model``, ``forecast``, ``metrics`` and ``holdout``.
    Metrics are measured on the final 28 observations and WAPE is a percentage
    (NaN when that holdout has zero total actual demand).
    """
    if isinstance(horizon, bool) or not isinstance(horizon, (int, np.integer)) or horizon < 1:
        raise ValueError("horizon must be a positive integer.")
    frame = _validated_series(sales_df, product_id)
    if len(frame) <= _HOLDOUT_DAYS:
        raise ValueError("At least 29 observations are required for the 28-day holdout.")
    train, test = frame.iloc[:-_HOLDOUT_DAYS], frame.iloc[-_HOLDOUT_DAYS:]
    origin = frame["date"].iloc[0]
    y_train, y_test = train["units_sold"].to_numpy(), test["units_sold"].to_numpy()

    # Baseline is fixed at the final seven training observations for the full holdout.
    baseline_value = float(y_train[-7:].mean())
    baseline_holdout = np.full(len(test), baseline_value)
    train_x = _features(train["date"], train["promotion"], train["holiday"], origin)
    test_x = _features(test["date"], test["promotion"], test["holiday"], origin).reindex(columns=train_x.columns, fill_value=0)
    regressor = LinearRegression().fit(train_x, y_train)
    regression_holdout = np.maximum(0, regressor.predict(test_x))
    baseline_holdout = np.maximum(0, baseline_holdout)

    baseline_metrics = _metrics(y_test, baseline_holdout)
    regression_metrics = _metrics(y_test, regression_holdout)
    metrics = pd.DataFrame([
        {"model": "Rolling mean", "mae": baseline_metrics[0], "rmse": baseline_metrics[1], "wape": baseline_metrics[2]},
        {"model": "Linear regression", "mae": regression_metrics[0], "rmse": regression_metrics[1], "wape": regression_metrics[2]},
    ], columns=["model", "mae", "rmse", "wape"])
    selected_model = "Rolling mean" if baseline_metrics[0] <= regression_metrics[0] else "Linear regression"

    future_dates = pd.date_range(frame["date"].iloc[-1] + pd.Timedelta(days=1), periods=int(horizon), freq="D")
    promotions = _flags(future_promotions, int(horizon), "future_promotions")
    holidays = _flags(future_holidays, int(horizon), "future_holidays")
    if selected_model == "Rolling mean":
        # Refit baseline on the final seven observations of the full history.
        predictions = np.full(int(horizon), float(frame["units_sold"].iloc[-7:].mean()))
    else:
        full_x = _features(frame["date"], frame["promotion"], frame["holiday"], origin)
        future_x = _features(future_dates, promotions, holidays, origin).reindex(columns=full_x.columns, fill_value=0)
        final_model = LinearRegression().fit(full_x, frame["units_sold"])
        predictions = final_model.predict(future_x)
    forecast = pd.DataFrame({"date": future_dates, "predicted_units": np.maximum(0, predictions)})
    holdout = pd.DataFrame({"date": test["date"].to_numpy(), "actual": y_test,
                            "baseline": baseline_holdout, "linear_regression": regression_holdout})
    return {"selected_model": selected_model, "forecast": forecast, "metrics": metrics, "holdout": holdout}
