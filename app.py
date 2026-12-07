
import streamlit as st
import pandas as pd

from sales_analyzer import (
     read_sales,
     calculate_total_revenue,
     find_best_selling_product,
     calculate_monthly_revenue,
     aggregate_product_sales,
     calculate_monthly_product_revenue,
     find_top_product_by_month
 )

# Page configuration
st.set_page_config(
    page_title="SalesAnalyzer",
    page_icon="ðŸ“Š",
    layout="wide"
)

# Load sales data
sales = read_sales("sales.csv")

if not sales:
    st.error("No valid sales data found.")
    st.stop()

# Prepare data
sales_df = pd.DataFrame(sales)
# Sidebar filters
st.sidebar.header("Sales Filters")

min_date = sales_df["date"].min()
max_date = sales_df["date"].max()

selected_dates = st.sidebar.date_input(
    "Select date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

all_products = sorted(sales_df["product"].unique())

selected_products = st.sidebar.multiselect(
    "Select products",
    options=all_products,
    default=all_products
)

# Apply filters
# Apply filters
if (
    isinstance(selected_dates, (tuple, list))
    and len(selected_dates) == 2
    and all(selected_dates)
):
    start_date, end_date = selected_dates

    filtered_df = sales_df[
        (sales_df["date"] >= start_date)
        & (sales_df["date"] <= end_date)
        & (sales_df["product"].isin(selected_products))
    ]

    filtered_sales = filtered_df.to_dict("records")

    if filtered_df.empty:
        st.warning("No sales found for the selected filters.")
        st.stop()

else:
    st.info("Please select a valid date range.")
    st.stop()



# Dashboard heading
st.title("ðŸ“Š SalesAnalyzer")
st.caption("Sales Performance Dashboard")

# Calculate KPI values
# Calculate KPI values using filtered data
total_revenue = calculate_total_revenue(filtered_sales)
total_units = filtered_df["quantity"].sum()
total_products = filtered_df["product"].nunique()

best_seller = find_best_selling_product(filtered_sales)

# Display KPI cards
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Revenue", f"â‚¹{total_revenue:,.0f}")
col2.metric("Units Sold", f"{total_units:,}")
col3.metric("Unique Products", total_products)
col4.metric("Best-Selling Product", best_seller["product name"])


# Monthly Revenue Trend

# Monthly Revenue Trend
st.divider()
st.subheader("Monthly Revenue Trend")

monthly_revenue = calculate_monthly_revenue(filtered_sales)

monthly_df = pd.DataFrame(
    list(monthly_revenue.items()),
    columns=["Month", "Revenue"]
)

monthly_df["Month"] = monthly_df["Month"].str.replace("-", " ", regex=False)

st.line_chart(
    monthly_df,
    x="Month",
    y="Revenue",
    x_label="Month",
    y_label="Revenue (â‚¹)"
)

# Product Performance
st.divider()
st.subheader("Product Revenue Performance")

# Aggregate revenue by product
product_summary = aggregate_product_sales(filtered_sales)

product_df = pd.DataFrame(product_summary)

# Sort products by revenue
product_df = product_df.sort_values(
    by="revenue",
    ascending=False
)
st.bar_chart(
    product_df,
    x="product",
    y="revenue",
    horizontal=True,
    x_label="Product",
    y_label="Revenue (â‚¹)"
)

# Units Sold by Product
st.subheader("Units Sold by Product")

quantity_df = product_df.sort_values(
    by="quantity",
    ascending=False
)

st.bar_chart(
    quantity_df,
    x="product",
    y="quantity",
    horizontal=True,
    x_label="Product",
    y_label="Units Sold"
)
# Monthly Product Leaders
st.divider()
st.subheader("Monthly Product Leaders")

monthly_product_revenue = calculate_monthly_product_revenue(
    filtered_sales
)

monthly_leaders = find_top_product_by_month(
    monthly_product_revenue
)

leaders_data = []

for month, result in monthly_leaders.items():
    leaders_data.append({
        "Month": month,
        "Top Product": (
            ", ".join(result["products"])
            if result["products"]
            else "No sales"
        ),
        "Revenue (â‚¹)": result["revenue"]
    })

leaders_df = pd.DataFrame(leaders_data)

st.dataframe(
    leaders_df,
    use_container_width=True,
    hide_index=True
)
# Sales Transactions
st.divider()
st.subheader("Sales Transactions")

transactions_df = filtered_df.copy()

transactions_df["Total Sale Value"] = (
    transactions_df["quantity"] * transactions_df["price"]
)

transactions_df = transactions_df.rename(columns={
    "date": "Sale Date",
    "product": "Product",
    "quantity": "Quantity",
    "price": "Unit Price"
})

st.dataframe(
    transactions_df[
        ["Sale Date", "Product", "Quantity",
         "Unit Price", "Total Sale Value"]
    ],
    use_container_width=True,
    hide_index=True
)
