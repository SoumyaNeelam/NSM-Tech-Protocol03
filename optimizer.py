import math


def recommend_stock(
    current_stock,
    lead_time_days,
    forecast_values,
    safety_days=1
):

    lead_time_days = int(lead_time_days)
    forecast = [float(v) for v in forecast_values]

    if current_stock < 0:
        raise ValueError("Stock cannot be negative")

    if lead_time_days < 1:
        raise ValueError("Lead time must be positive")

    if safety_days < 0:
        raise ValueError("Safety days cannot be negative")

    if len(forecast) < lead_time_days:
        raise ValueError("Forecast horizon is too short")

    if any(not math.isfinite(v) or v < 0 for v in forecast):
        raise ValueError("Invalid forecast values")

    # Expected demand during supplier lead time
    lead_demand = sum(forecast[:lead_time_days])

    average_daily_demand = lead_demand / lead_time_days

    # Safety stock based on configurable buffer days
    safety_stock = math.ceil(
        average_daily_demand * safety_days
    )

    reorder_point = math.ceil(
        lead_demand + safety_stock
    )

    recommended_purchase = max(
        0, reorder_point - current_stock
    )

    # Classify inventory status
    if current_stock < math.ceil(lead_demand):
        status = "Shortage Risk"

    elif current_stock < reorder_point:
        status = "Restock Required"

    elif current_stock > 2 * reorder_point:
        status = "Excess Stock"

    else:
        status = "Healthy"

    return {
        "daily_demand": round(average_daily_demand, 2),
        "lead_time_demand": round(lead_demand, 2),
        "safety_stock": safety_stock,
        "reorder_point": reorder_point,
        "recommended_purchase": recommended_purchase,
        "status": status
    }


if __name__ == "__main__":

    result = recommend_stock(
        current_stock=25,
        lead_time_days=3,
        forecast_values=[10, 10, 10],
        safety_days=1
    )

    print(result)

    assert result["reorder_point"] == 40
    assert result["recommended_purchase"] == 15

    print("Inventory optimization test passed!")