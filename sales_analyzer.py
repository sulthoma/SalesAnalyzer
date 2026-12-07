import csv
import sys
from datetime import datetime
import argparse


def read_sales(filename):
    """Read and validate dated sales transactions from a CSV file."""
    sales = []
    required_columns = ["date", "product", "quantity", "price"]

    try:
        with open(filename, "r", newline="") as file:
            reader = csv.DictReader(file)

            if reader.fieldnames is None:
                print("CSV file is empty or missing headers.")
                return []

            for column in required_columns:
                if column not in reader.fieldnames:
                    print(f"Missing column: {column}")
                    return []

            for row in reader:
                try:
                    sale_date = datetime.strptime(
                        row["date"].strip(), "%Y-%m-%d"
                    ).date()
                    product = row["product"].strip()
                    quantity = int(row["quantity"])
                    price = int(row["price"])
                except (ValueError, AttributeError):
                    print("Invalid sales data. Skipping row.")
                    continue

                if not product:
                    print("Product name is missing. Skipping row.")
                    continue

                if quantity <= 0 or price < 0:
                    print("Quantity and price cannot be negative. Skipping row.")
                    continue

                sales.append({
                    "date": sale_date,
                    "product": product,
                    "quantity": quantity,
                    "price": price
                })

    except FileNotFoundError:
        print(f"CSV file not found: {filename}")

    return sales


def calculate_daily_revenue(sales):
    """Calculate total revenue for each sales date."""
    daily_revenue = {}

    for sale in sales:
        date = sale["date"]
        revenue = sale["quantity"] * sale["price"]

        daily_revenue[date] = daily_revenue.get(date, 0) + revenue

    return daily_revenue

def calculate_monthly_revenue(sales):
    """Calculate monthly revenue, including months without transactions."""

    monthly_revenue = {}

    # 1. Calculate revenue for each month
    for sale in sales:
        month = sale["date"].strftime("%Y-%m")
        revenue = sale["quantity"] * sale["price"]

        monthly_revenue[month] = monthly_revenue.get(month, 0) + revenue

    # 2. Handle empty input
    if not monthly_revenue:
        return {}

    # 3. Identify the first and last months
    first_month = min(monthly_revenue)
    last_month = max(monthly_revenue)

    current_month = datetime.strptime(first_month, "%Y-%m")
    end_month = datetime.strptime(last_month, "%Y-%m")

    # 4. Fill missing months
    while current_month <= end_month:
        month_key = current_month.strftime("%Y-%m")

        monthly_revenue.setdefault(month_key, 0)

        # Move to the next calendar month
        if current_month.month == 12:
            current_month = current_month.replace(
                year=current_month.year + 1,
                month=1
            )
        else:
            current_month = current_month.replace(
                month=current_month.month + 1
            )

    # 5. Return chronologically sorted results
    return dict(sorted(monthly_revenue.items()))


def calculate_monthly_product_revenue(sales):
    """Calculate revenue for each product in each month."""
    monthly_product_revenue = {}

    for sale in sales:
        month = sale["date"].strftime("%Y-%m")
        product = sale["product"]
        revenue = sale["quantity"] * sale["price"]

        if month not in monthly_product_revenue:
            monthly_product_revenue[month] = {}

        monthly_product_revenue[month][product] = (
            monthly_product_revenue[month].get(product, 0) + revenue
        )

    if not monthly_product_revenue:
        return {}

    first_month = min(monthly_product_revenue)
    last_month = max(monthly_product_revenue)

    current_month = datetime.strptime(first_month, "%Y-%m")
    end_month = datetime.strptime(last_month, "%Y-%m")

    while current_month <= end_month:
        month_key = current_month.strftime("%Y-%m")
        monthly_product_revenue.setdefault(month_key, {})

        if current_month.month == 12:
            current_month = current_month.replace(
                year=current_month.year + 1,
                month=1
            )
        else:
            current_month = current_month.replace(
                month=current_month.month + 1
            )

    return dict(sorted(monthly_product_revenue.items()))

def find_top_product_by_month(monthly_product_revenue):
    """Find the highest-revenue product(s) for each month."""
    monthly_top_products = {}

    for month, products in monthly_product_revenue.items():
        if not products:
            monthly_top_products[month] = {
                "products": [],
                "revenue": None
            }
            continue

        highest_revenue = max(products.values())

        top_products = [
            product
            for product, revenue in products.items()
            if revenue == highest_revenue
        ]

        monthly_top_products[month] = {
            "products": top_products,
            "revenue": highest_revenue
        }

    return monthly_top_products


def find_best_sales_day(daily_revenue):
    """Return the date with the highest total revenue."""
    if not daily_revenue:
        return None

    return max(daily_revenue, key=daily_revenue.get)

def export_daily_summary(daily_revenue, filename):
    """Export daily revenue to a CSV file sorted by date."""
    with open(filename, "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow(["date", "revenue"])

        for date in sorted(daily_revenue):
            writer.writerow([date, daily_revenue[date]])

def read_products(filename):
    """Read and validate product rows from a CSV file."""
    products = []
    try:
        with open(filename, "r", newline="") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames is None:
                print("CSV file is empty or missing headers.")
                return []
            required_columns = ["product", "quantity", "price"]
            for column in required_columns:
                if column not in reader.fieldnames:
                    print(f"Missing column: {column}")
                    return []
            for row in reader:
                if not row["product"].strip():
                    print("Product name is missing. Skipping row.")
                    continue
                if row["quantity"] == "" or row["price"] == "":
                    print("Quantity or price is missing. Skipping row.")
                    continue
                try:
                    quantity = int(row["quantity"])
                    price = int(row["price"])
                except ValueError:
                    print("Invalid quantity or price. Skipping this product.")
                    continue
                if quantity < 0 or price < 0:
                    print("Quantity and price cannot be negative. Skipping row.")
                    continue
                row["product"] = row["product"].strip()
                row["quantity"] = quantity
                row["price"] = price
                products.append(row)
    except FileNotFoundError:
        print(f"CSV file not found: {filename}")
    return products


def validate_product_name(products):
    if not products:
        return False
    for row in products:
        if not row["product"].strip():
            return False
    return True


def validate_quantity(products):
    if not products:
        return False
    for row in products:
        if type(row["quantity"]) != int or row["quantity"] < 0:
            return False
    return True


def validate_price(products):
    if not products:
        return False
    for row in products:
        if type(row["price"]) != int or row["price"] < 0:
            return False
    return True


def validate_products(products):
    return (validate_product_name(products)
            and validate_quantity(products)
            and validate_price(products))


def calculate_total_revenue(products):
    if not products:
        return 0
    if not validate_products(products):
        raise ValueError("Invalid product data.")
    total_revenue = 0
    for row in products:
        total_revenue += row["quantity"] * row["price"]
    return total_revenue


def find_best_selling_product(products):
    aggregated_products = aggregate_product_sales(products)

    if not aggregated_products:
        return {"product name": None, "Highest revenue": 0}

    best_product = max(
        aggregated_products,
        key=lambda row: row["revenue"]
    )

    return {
        "product name": best_product["product"],
        "Highest revenue": best_product["revenue"]
    }


def find_best_selling_by_quantity(products):
    aggregated_products = aggregate_product_sales(products)

    if not aggregated_products:
        return {"product": None, "quantity": 0}

    best_product = max(
        aggregated_products,
        key=lambda row: row["quantity"]
    )

    return {
        "product": best_product["product"],
        "quantity": best_product["quantity"]
    }


def calculate_average_revenue(products):
    if not isinstance(products, list):
        raise TypeError("products must be a list")

    if not products:
        return None

    total_revenue = 0
    for row in products:
        total_revenue += row["quantity"] * row["price"]

    return total_revenue / len(products)


def single_loop_calc(products):
    total_revenue = 0
    high_revenue = 0
    best_product = None
    high_quantity = 0
    high_product = None
    for row in products:
        quantity = row["quantity"]
        price = row["price"]
        revenue = quantity * price
        total_revenue += revenue
        if revenue > high_revenue:
            high_revenue = revenue
            best_product = row["product"]
        if quantity > high_quantity:
            high_quantity = quantity
            high_product = row["product"]
    return {
        "total_revenue": total_revenue,
        "best_selling_product": best_product,
        "best_selling_by_quantity": high_product,
        "highest_revenue": high_revenue,
        "highest_quantity": high_quantity
    }


def sort_products_by_revenue(products, ascending=False):
    aggregated_products = aggregate_product_sales(products)

    sales = []
    for row in aggregated_products:
        sales.append((row["product"], row["revenue"]))

    return sorted(
        sales,
        key=lambda item: item[1],
        reverse=not ascending
    )

def aggregate_product_sales(products):
    product_summary = {}

    for row in products:
        product = row["product"]
        quantity = row["quantity"]
        revenue = quantity * row["price"]

        if product not in product_summary:
            product_summary[product] = {
                "product": product,
                "quantity": 0,
                "revenue": 0
            }

        product_summary[product]["quantity"] += quantity
        product_summary[product]["revenue"] += revenue

    return list(product_summary.values())

def find_top_2_products(products):
    return sort_products_by_revenue(products)[:2]


def find_top_2_products_by_quantity(products):
    aggregated_products = aggregate_product_sales(products)

    sorted_products = sorted(
        aggregated_products,
        key=lambda row: row["quantity"],
        reverse=True
    )

    return [
        row["product"]
        for row in sorted_products[:2]
    ]


def find_top_3_products(products):
    return sort_products_by_revenue(products)[:3]

def find_top_products(products, n):
    return sort_products_by_revenue(products)[:n]

def find_bottom_products(products, n):
    return sort_products_by_revenue(
        products,
        ascending=True
    )[:n]

def rank_products(products):
    sorted_products = sort_products_by_revenue(products)
    return [(rank, product, revenue)
            for rank, (product, revenue) in enumerate(sorted_products, start=1)]

def print_rankings(products):
    print("========== PRODUCT RANKING ==========")
    for rank, product, revenue in rank_products(products):
        print(f"{rank}. {product} - ₹{revenue}")


def generate_sales_report(products):
    return {
        "total_revenue": calculate_total_revenue(products),
        "best_selling_product": find_best_selling_product(products),
        "best_selling_by_quantity": find_best_selling_by_quantity(products),
        "average_revenue": calculate_average_revenue(products),
        "total_products": len(aggregate_product_sales(products)),
        "product_ranking": rank_products(products)
    }


def format_sales_report(report):
    lines = [
        "================ SALES REPORT ================",
        f"Total Revenue: ₹ {report['total_revenue']}"
    ]

    average_revenue = report["average_revenue"]
    if average_revenue is None:
        lines.append("Average Revenue: N/A")
    else:
        lines.append(f"Average Revenue: ₹ {round(average_revenue, 2)}")

    lines.append(f"Total products: {report['total_products']}")

    best_product = report["best_selling_product"]
    if best_product["product name"] is None:
        lines.append("Best selling product: N/A")
    else:
        lines.append(f"Best selling product: {best_product['product name']}")
        lines.append(f"Highest revenue: ₹ {best_product['Highest revenue']}")

    best_quantity = report["best_selling_by_quantity"]
    if best_quantity["product"] is None:
        lines.append("Best selling quantity: N/A")
    else:
        lines.append(f"Best selling quantity by product: {best_quantity['product']}")
        lines.append(f"Best selling quantity: {best_quantity['quantity']}")

    lines.append("")
    lines.append("============= PRODUCT RANKING ===============")

    if not report["product_ranking"]:
        lines.append("No products to rank.")
    else:
        for rank, product, revenue in report["product_ranking"]:
            lines.append(f"{rank}. {product} - ₹{revenue}")

    lines.append("==============================================")

    return "\n".join(lines)


def print_sales_report(report):
    print(format_sales_report(report))


def export_sales_report(report, filename):
    report_text = format_sales_report(report)

    with open(filename, "w", encoding="utf-8") as file:
        file.write(report_text)

def calculate_monthly_growth(monthly_revenue):
    """Calculate month-over-month revenue growth percentages."""
    monthly_growth = {}
    sorted_months = sorted(monthly_revenue)

    for index, month in enumerate(sorted_months):
        if index == 0:
            monthly_growth[month] = None
            continue

        previous_month = sorted_months[index - 1]
        previous_revenue = monthly_revenue[previous_month]
        current_revenue = monthly_revenue[month]

        if previous_revenue == 0:
            monthly_growth[month] = None
        else:
            growth = (
                (current_revenue - previous_revenue)
                / previous_revenue
            ) * 100

            monthly_growth[month] = growth

    return monthly_growth


def find_best_sales_month(monthly_revenue):
    """Find the month with the highest revenue."""
    if not monthly_revenue:
        return None

    best_month = max(monthly_revenue, key=monthly_revenue.get)

    return best_month

def export_monthly_summary(monthly_revenue, filename):
    """Export monthly revenue and growth percentages to a CSV file."""
    monthly_growth = calculate_monthly_growth(monthly_revenue)

    with open(filename, mode="w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow(["month", "revenue", "growth_percentage"])

        for month in sorted(monthly_revenue):
            growth = monthly_growth[month]

            if growth is not None:
                growth = round(growth, 2)
            else:
                growth = ""

            writer.writerow([month, monthly_revenue[month], growth])








def export_product_ranking_to_csv(report, filename):
    with open(filename, mode="w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow(["rank", "product", "revenue"])
        writer.writerows(report["product_ranking"])

def main():
    parser = argparse.ArgumentParser(description="Sales Analyzer")

    parser.add_argument("filename", nargs="?", default="products.csv")
    parser.add_argument("output_filename", nargs="?")
    parser.add_argument("ranking_filename", nargs="?")

    parser.add_argument(
        "--daily",
        nargs=2,
        metavar=("SALES_FILE", "SUMMARY_FILE"),
        help="Analyze daily sales and export the summary")

    parser.add_argument(
        "--monthly",
        nargs=2,
        metavar=("SALES_FILE", "SUMMARY_FILE"),
        help="Analyze monthly sales and export the summary"
    )



    args = parser.parse_args()

    products = read_products(args.filename)
    report = generate_sales_report(products)
    print_sales_report(report)

    if args.output_filename:
        export_sales_report(report, args.output_filename)

    if args.ranking_filename:
        export_product_ranking_to_csv(report, args.ranking_filename)

    if args.daily:
        sales = read_sales(args.daily[0])
        daily_revenue = calculate_daily_revenue(sales)
        best_day = find_best_sales_day(daily_revenue)

        export_daily_summary(daily_revenue, args.daily[1])

        if best_day is None:
            print("No valid daily sales data available.")
        else:
            print(
                f"Best sales day: {best_day} "
                f"- Revenue: ₹{daily_revenue[best_day]}"
            )
    if args.monthly:
        sales = read_sales(args.monthly[0])
        monthly_revenue = calculate_monthly_revenue(sales)
        best_month = find_best_sales_month(monthly_revenue)

        export_monthly_summary(monthly_revenue, args.monthly[1])

        if best_month is None:
            print("No valid monthly sales data available.")
        else:
            print(
                f"Best sales month: {best_month} "
                f"- Revenue: ₹{monthly_revenue[best_month]}"
            )

        monthly_product_revenue = calculate_monthly_product_revenue(sales)
        monthly_top_products = find_top_product_by_month(monthly_product_revenue)
        print("\nMONTHLY PRODUCT LEADERS")
        for month, result in monthly_top_products.items():
            if result["products"]:
                product_names = ", ".join(result["products"])
                print(f"{month}: {product_names} - ₹{result['revenue']}")
            else:
                print(f"{month}: No sales")

if __name__ == "__main__":
    main()
