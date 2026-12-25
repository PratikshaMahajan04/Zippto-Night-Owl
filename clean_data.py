
import pandas as pd

# 1. Load original dataset
df = pd.read_csv("orders.csv")

print("Dataset Loaded Successfully!")
print("Original Total Rows:", len(df))

# 2. Count raw UTC timestamps (Q11)
raw_utc_mask = df["created_at"].astype(str).str.endswith(("Z", "+00:00"))
raw_utc_count = raw_utc_mask.sum()

print("\nRaw UTC Timestamp Rows:", raw_utc_count)

# 3. Check source systems
print("\nSource System Counts:")
print(df["source_system"].value_counts())

# 4. Remove exact duplicate rows
original_rows = len(df)
df = df.drop_duplicates().copy()
duplicates_removed = original_rows - len(df)

print("\nDuplicate Rows Removed:", duplicates_removed)
print("Rows After Duplicate Removal:", len(df))

# 5. Standardize city names
df["city"] = df["city"].str.strip().str.title()

df["city"] = df["city"].replace({
    "Bangalore": "Bengaluru",
    "Blr": "Bengaluru",
    "Bombay": "Mumbai",
    "Gurgaon": "Gurugram",
    "Hyd": "Hyderabad"
})

print("\nCleaned City Names:")
print(df["city"].value_counts())

# 6. Convert timestamps to IST
# app timestamps are already IST (naive)
# legacy_pos timestamps are UTC

app_mask = df["source_system"] == "app"
legacy_mask = df["source_system"] == "legacy_pos"

app_time = pd.to_datetime(
    df.loc[app_mask, "created_at"],
    format="mixed",
    errors="coerce"
)

legacy_time = pd.to_datetime(
    df.loc[legacy_mask, "created_at"],
    format="mixed",
    errors="coerce",
    utc=True
)

df["created_at"] = pd.Series(
    pd.NaT,
    index=df.index,
    dtype="datetime64[ns, Asia/Kolkata]"
)

df.loc[app_mask, "created_at"] = (
    app_time.dt.tz_localize("Asia/Kolkata")
)

df.loc[legacy_mask, "created_at"] = (
    legacy_time.dt.tz_convert("Asia/Kolkata")
)

print("\nTimestamps Converted to IST:")
print(df["created_at"].head(10))

print("\nMissing Timestamps After Conversion:", df["created_at"].isna().sum())

# 7. Separate delivered, refund and cancelled records
# Remove test orders but retain all real order statuses

df = df[df["is_test"] == False].copy()

delivered_orders = df[df["status"] == "DELIVERED"].copy()
refunds = df[df["status"] == "REFUNDED"].copy()
cancelled_orders = df[df["status"] == "CANCELLED"].copy()

# 8. Reset indexes
delivered_orders.reset_index(drop=True, inplace=True)
refunds.reset_index(drop=True, inplace=True)
cancelled_orders.reset_index(drop=True, inplace=True)

# 9. Display final results
print("\n========== CLEANING SUMMARY ==========")

print("Duplicate Rows Removed:", duplicates_removed)
print("Raw UTC Timestamp Rows:", raw_utc_count)

print("\nDelivered Orders:", len(delivered_orders))
print("Refund Records:", len(refunds))
print("Cancelled Orders:", len(cancelled_orders))

print("\nTest Orders Remaining:", df["is_test"].sum())

print("\nCity-wise Delivered Orders:")
print(delivered_orders["city"].value_counts())

print("\nDelivered Orders by Source:")
print(delivered_orders["source_system"].value_counts())

# 11. Identify Night and Day Orders

delivered_orders["hour"] = delivered_orders["created_at"].dt.hour

delivered_orders["time_period"] = delivered_orders["hour"].apply(
    lambda x: "Night" if 0 <= x < 4 else "Day"
)

print("\nNight vs Day Orders:")
print(delivered_orders["time_period"].value_counts())

# 10. Save cleaned datasets
df.to_csv("cleaned_all_orders.csv", index=False)
delivered_orders.to_csv("cleaned_delivered_orders.csv", index=False)
refunds.to_csv("cleaned_refunds.csv", index=False)
cancelled_orders.to_csv("cleaned_cancelled_orders.csv", index=False)

print("\nCleaned CSV files saved successfully!")
