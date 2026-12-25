
import pandas as pd

# ==========================================
# 1. LOAD DATASETS
# ==========================================

orders = pd.read_csv("cleaned_delivered_orders.csv")
refunds = pd.read_csv("cleaned_refunds.csv")
raw_data = pd.read_csv("orders.csv")

print("\n========== DATA LOADED ==========")
print("Delivered Rows:", len(orders))
print("Refund Rows:", len(refunds))


# ==========================================
# 2. QUESTION 10 - EXACT DUPLICATE ROWS
# ==========================================

exact_duplicates_removed = (
    len(raw_data) - len(raw_data.drop_duplicates())
)

print("\n========== QUESTION 10 ==========")
print("Exact Duplicate Rows Removed:", exact_duplicates_removed)


# ==========================================
# 3. QUESTION 11 - RAW UTC TIMESTAMPS
# ==========================================

raw_utc_mask = (
    raw_data["created_at"]
    .astype(str)
    .str.endswith(("Z", "+00:00"))
)

raw_utc_count = raw_utc_mask.sum()

print("\n========== QUESTION 11 ==========")
print("Raw UTC Timestamp Rows:", raw_utc_count)


# ==========================================
# 4. CONVERT TIMESTAMPS TO IST
# ==========================================

orders["created_at"] = pd.to_datetime(
    orders["created_at"],
    utc=True,
    errors="coerce"
).dt.tz_convert("Asia/Kolkata")

refunds["created_at"] = pd.to_datetime(
    refunds["created_at"],
    utc=True,
    errors="coerce"
).dt.tz_convert("Asia/Kolkata")


# ==========================================
# 5. STANDARDIZE ORDER IDs
# ==========================================

orders["order_id"] = (
    orders["order_id"].astype(str).str.strip()
)

refunds["order_id"] = (
    refunds["order_id"].astype(str).str.strip()
)

# Remove -R suffix from refund Order IDs
refunds["original_order_id"] = (
    refunds["order_id"].str.replace(
        r"-R$", "", regex=True
    )
)


# ==========================================
# 6. REMOVE REPEATED DELIVERED ORDER IDs
# ==========================================

before_dedup = len(orders)

orders = orders.drop_duplicates(
    subset=["order_id"],
    keep="first"
).copy()

repeated_order_rows_removed = before_dedup - len(orders)

print("\n========== DUPLICATE ORDER ID CHECK ==========")
print("Rows Before:", before_dedup)
print("Rows After:", len(orders))
print("Repeated Order ID Rows Removed:", repeated_order_rows_removed)
print("Remaining Duplicate IDs:", orders["order_id"].duplicated().sum())


# ==========================================
# 7. QUESTION 1 - DELIVERED ORDERS
# ==========================================

print("\n========== QUESTION 1 ==========")
print("Total Unique Delivered Orders:", len(orders))


# ==========================================
# 8. FILTER ORDERS SINCE LAUNCH
# ==========================================

launch_date = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

orders_since_launch = orders[
    orders["created_at"] >= launch_date
].copy()

print("\n========== SINCE LAUNCH ==========")
print("Delivered Orders Since Launch:", len(orders_since_launch))


# ==========================================
# 9. QUESTION 2 - CITY-WISE NET GMV
# ==========================================

# Get original Order IDs since launch
launch_order_ids = orders_since_launch["order_id"].unique()

# Match refunds using original Order IDs
launch_refunds = refunds[
    refunds["original_order_id"].isin(launch_order_ids)
].copy()

# Calculate total refund per original Order ID
refunds_by_order = (
    launch_refunds.groupby("original_order_id")["gmv"]
    .sum()
    .rename("Refunds")
)

# Attach refunds to delivered orders
orders_since_launch = orders_since_launch.merge(
    refunds_by_order,
    left_on="order_id",
    right_index=True,
    how="left",
    validate="one_to_one"
)

orders_since_launch["Refunds"] = (
    orders_since_launch["Refunds"].fillna(0)
)

# City-wise GMV and Refunds
city_result = orders_since_launch.groupby("city").agg(
    GMV=("gmv", "sum"),
    Refunds=("Refunds", "sum")
)

# Refunds are negative values
city_result["Net GMV"] = (
    city_result["GMV"] + city_result["Refunds"]
)

city_result = city_result.sort_values(
    "Net GMV",
    ascending=False
)

city_result["Rank"] = range(1, len(city_result) + 1)

print("\n========== QUESTION 2 ==========")
print("City-wise Net GMV Since Launch:")
print(city_result.round(2))

print("\nRefund Matching Check:")
print("Matched Refund Records:", len(launch_refunds))
print("Unique Refunded Orders:", launch_refunds["original_order_id"].nunique())
print("Matched Refund GMV:", round(launch_refunds["gmv"].sum(), 2))


# ==========================================
# 10. IDENTIFY NIGHT AND DAY ORDERS
# ==========================================

orders_since_launch["hour"] = (
    orders_since_launch["created_at"].dt.hour
)

orders_since_launch["time_period"] = (
    orders_since_launch["hour"].apply(
        lambda hour: "Night" if 0 <= hour < 4 else "Day"
    )
)


# ==========================================
# 11. QUESTION 3 - NIGHT ORDER SHARE
# ==========================================

total_orders = orders_since_launch["order_id"].nunique()

night_orders = orders_since_launch[
    orders_since_launch["time_period"] == "Night"
]["order_id"].nunique()

night_percentage = (
    night_orders / total_orders * 100
    if total_orders > 0 else 0
)

print("\n========== QUESTION 3 ==========")
print("Total Delivered Orders Since Launch:", total_orders)
print("Night Orders:", night_orders)
print("Night Orders Percentage:", round(night_percentage, 2), "%")


# ==========================================
# 12. QUESTION 4 - NIGHT VS DAY AOV
# ==========================================

aov_result = orders_since_launch.groupby(
    "time_period"
).agg(
    Total_GMV=("gmv", "sum"),
    Total_Orders=("order_id", "nunique")
)

aov_result["AOV"] = (
    aov_result["Total_GMV"] / aov_result["Total_Orders"]
)

print("\n========== QUESTION 4 ==========")
print("Night vs Day AOV:")
print(aov_result.round(2))

# ==========================================
# 13. QUESTION 5 - ON-TIME DELIVERY %
# ==========================================

orders_since_launch["on_time"] = (
    orders_since_launch["delivered_minutes"]
    <= orders_since_launch["promised_minutes"]
)

on_time_result = orders_since_launch.groupby(
    "time_period"
).agg(
    Total_Orders=("order_id", "nunique"),
    On_Time_Orders=("on_time", "sum")
)

on_time_result["On_Time_Percentage"] = (
    on_time_result["On_Time_Orders"]
    / on_time_result["Total_Orders"] * 100
)

print("\n========== QUESTION 5 ==========")
print("Night vs Day On-Time Delivery:")
print(on_time_result.round(2))


# ==========================================
# QUESTION 6 - CONTRIBUTION MARGIN
# ==========================================

import json

# Load cost details
with open("cost_sheet.json", "r") as file:
    cost_sheet = json.load(file)

rider_costs = pd.read_csv("cost_rider_by_hour.csv")
stores = pd.read_csv("stores.csv")

gross_margin = cost_sheet["gross_margin_on_goods"]
packaging_cost = cost_sheet["packaging_cost_per_order"]
night_store_cost = cost_sheet["night_store_cost_per_store_per_night_inr"]

# Rider cost based on order hour
rider_cost_map = dict(zip(
    rider_costs["hour"],
    rider_costs["rider_cost_per_order"]
))

orders_since_launch["rider_cost"] = (
    orders_since_launch["hour"].map(rider_cost_map)
)

# Calculate net revenue
orders_since_launch["net_revenue"] = (
    (orders_since_launch["gmv"] - orders_since_launch["discount"])
    * gross_margin
    + orders_since_launch["delivery_fee"]
)

# Contribution before night store cost
orders_since_launch["base_contribution"] = (
    orders_since_launch["net_revenue"]
    - orders_since_launch["rider_cost"]
    - packaging_cost
)

# Count all calendar nights since launch
first_night = launch_date.date()
last_night = orders_since_launch["created_at"].max().date()

total_nights = (last_night - first_night).days + 1

# Count night-enabled stores
night_enabled_stores = stores[
    stores["night_enabled"] == True
]

total_night_store_cost = (
    len(night_enabled_stores)
    * total_nights
    * night_store_cost
)

# Group Night and Day
cm_result = orders_since_launch.groupby("time_period").agg(
    Total_Orders=("order_id", "nunique"),
    Base_Contribution=("base_contribution", "sum")
)

# Apply night store cost
cm_result["Night_Store_Cost"] = 0.0

cm_result.loc["Night", "Night_Store_Cost"] = (
    total_night_store_cost
)

cm_result["Total_Contribution_Margin"] = (
    cm_result["Base_Contribution"]
    - cm_result["Night_Store_Cost"]
)

cm_result["Contribution_Margin_Per_Order"] = (
    cm_result["Total_Contribution_Margin"]
    / cm_result["Total_Orders"]
)

print("\n========== QUESTION 6 ==========")
print("Total Calendar Nights:", total_nights)
print("Night Enabled Stores:", len(night_enabled_stores))
print("Total Night Store Cost:", round(total_night_store_cost, 2))
print("\nNight vs Day Contribution Margin:")
print(cm_result.round(2))

# Save result
cm_result.to_csv("night_day_contribution_margin.csv")


# ==========================================
# QUESTION 7 - CITY-WISE NIGHT CONTRIBUTION
# ==========================================

# Calculate night orders city-wise
night_city = orders_since_launch[
    orders_since_launch["time_period"] == "Night"
].copy()

city_cm = night_city.groupby("city").agg(
    Night_Orders=("order_id", "nunique"),
    Base_Contribution=("base_contribution", "sum")
)

# Each city has 4 night-enabled stores
stores_per_city = night_enabled_stores.groupby("city").size()

city_cm["Night_Store_Cost"] = (
    stores_per_city.reindex(city_cm.index).fillna(0)
    * total_nights
    * night_store_cost
)

city_cm["Total_Contribution"] = (
    city_cm["Base_Contribution"]
    - city_cm["Night_Store_Cost"]
)

city_cm["Contribution_Per_Night_Order"] = (
    city_cm["Total_Contribution"]
    / city_cm["Night_Orders"]
)

city_cm = city_cm.sort_values(
    "Contribution_Per_Night_Order"
)

print("\n========== QUESTION 7 ==========")
print("City-wise Night Contribution Margin:")
print(city_cm.round(2))

print("\nMost Negative City:")
print(city_cm["Contribution_Per_Night_Order"].idxmin())

# Save result
city_cm.to_csv("city_wise_night_contribution.csv")


# ==========================================
# QUESTION 8 - NIGHT REPEAT RATE
# ==========================================

night_customer_orders = night_city.groupby("customer_id")[
    "order_id"
].nunique()

total_night_customers = len(night_customer_orders)

repeat_night_customers = (
    night_customer_orders >= 2
).sum()

night_repeat_rate = (
    repeat_night_customers / total_night_customers * 100
    if total_night_customers > 0 else 0
)

print("\n========== QUESTION 8 ==========")
print("Customers with At Least One Night Order:",
      total_night_customers)

print("Customers with 2 or More Night Orders:",
      repeat_night_customers)

print("Night Repeat Rate:",
      round(night_repeat_rate, 2), "%")


# ==========================================
# QUESTION 9 - REFUND RATE NIGHT VS DAY
# ==========================================

# Link refunds to original orders
refunds_since_launch = launch_refunds.copy()

# Merge original order time period with refund records
refunds_since_launch = refunds_since_launch.merge(
    orders_since_launch[["order_id", "time_period"]],
    left_on="original_order_id",
    right_on="order_id",
    how="inner"
)

# Calculate refund GMV by Night and Day
refund_result = refunds_since_launch.groupby(
    "time_period"
).agg(
    Refunded_GMV=("gmv", "sum")
)

# Get original GMV by Night and Day
refund_result["Total_GMV"] = (
    orders_since_launch.groupby("time_period")["gmv"].sum()
)

refund_result["Refund_Rate_Percentage"] = (
    refund_result["Refunded_GMV"].abs()
    / refund_result["Total_GMV"] * 100
)

print("\n========== QUESTION 9 ==========")
print("Night vs Day Refund Rate:")
print(refund_result.round(2))

# Save result
refund_result.to_csv("night_day_refund_rate.csv")


# ==========================================
# QUESTION 12 - FREE DELIVERY EXPERIMENT
# ==========================================

# Load experiment assignment
experiment = pd.read_csv("experiment_assignment.csv")

# Count night orders for each customer
night_orders_customer = night_city.groupby(
    "customer_id"
)["order_id"].nunique().reset_index(name="night_orders")

# Merge all assigned customers with their night orders
experiment_result = experiment.merge(
    night_orders_customer,
    on="customer_id",
    how="left"
)

# Customers with no night orders should have zero
experiment_result["night_orders"] = (
    experiment_result["night_orders"].fillna(0)
)

# Calculate group-wise results
experiment_summary = experiment_result.groupby(
    "experiment_group"
).agg(
    Assigned_Users=("customer_id", "nunique"),
    Total_Night_Orders=("night_orders", "sum")
)

# Night orders per assigned user
experiment_summary["Night_Orders_Per_User"] = (
    experiment_summary["Total_Night_Orders"]
    / experiment_summary["Assigned_Users"]
)

# Calculate percentage lift
free_delivery_rate = experiment_summary.loc[
    "free_delivery", "Night_Orders_Per_User"
]

control_rate = experiment_summary.loc[
    "control", "Night_Orders_Per_User"
]

percentage_lift = (
    (free_delivery_rate - control_rate)
    / control_rate * 100
)

print("\n========== QUESTION 12 ==========")
print("Experiment Results:")
print(experiment_summary.round(4))

print("\nFree Delivery Night Orders per User:",
      round(free_delivery_rate, 4))

print("Control Night Orders per User:",
      round(control_rate, 4))

print("Percentage Lift:",
      round(percentage_lift, 2), "%")

# Save result
experiment_summary.to_csv("experiment_results.csv")


# ==========================================
# 13. FINAL DUPLICATE CHECK
# ==========================================

print("\n========== FINAL DUPLICATE CHECK ==========")
print("Total Rows:", len(orders_since_launch))
print("Unique Order IDs:", orders_since_launch["order_id"].nunique())
print(
    "Remaining Duplicate IDs:",
    orders_since_launch["order_id"].duplicated().sum()
)


# ==========================================
# 14. SAVE ANALYSIS FILES
# ==========================================

orders_since_launch.to_csv(
    "analysis_since_launch.csv",
    index=False
)

city_result.to_csv("city_wise_net_gmv.csv")
aov_result.to_csv("night_day_aov.csv")

print("\nAnalysis files saved successfully!")
print("\n========== ANALYSIS COMPLETED ==========")
