import unittest
from datetime import datetime
import tempfile
import os
import csv
import sales_analyzer
from unittest.mock import patch
from pathlib import Path

from sales_analyzer import (
    calculate_total_revenue,
    calculate_average_revenue,
    find_best_selling_product,
    find_best_selling_by_quantity,
    validate_products,
    read_products,
    sort_products_by_revenue,
    generate_sales_report
)

class TestSalesAnalyzer(unittest.TestCase):

    def setUp(self):
        self.products = [
            {"product": "Laptop", "quantity": 2, "price": 100},
            {"product": "Mouse", "quantity": 3, "price": 50}
        ]
        self.temp_filename = None

    def tearDown(self):
        if self.temp_filename is not None and os.path.exists(self.temp_filename):
            os.remove(self.temp_filename)

    def test_sort_products_by_revenue_with_tie(self):
        products = [
            {"product": "Laptop", "quantity": 2, "price": 500},
            {"product": "Monitor", "quantity": 1, "price": 1000},
            {"product": "Mouse", "quantity": 3, "price": 20}
        ]

        result = sort_products_by_revenue(products)
        self.assertEqual(
            result,
            [("Laptop", 1000), ("Monitor", 1000), ("Mouse", 60)]
        )

    def test_export_product_ranking_to_csv(self):
        report = generate_sales_report(self.products)

        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".csv",
            newline="",
            delete=False
        ) as file:
            self.temp_filename = file.name

        sales_analyzer.export_product_ranking_to_csv(
            report,
            self.temp_filename
        )

        with open(
            self.temp_filename,
            mode="r",
            newline=""
        ) as file:
            rows = list(csv.reader(file))

        expected_rows = [
            ["rank", "product", "revenue"],
            ["1", "Laptop", "200"],
            ["2", "Mouse", "150"]
        ]

        self.assertEqual(rows, expected_rows)


    def test_export_product_ranking_aggregates_repeated_products(self):
        products = [
            {"product": "Laptop", "quantity": 2, "price": 100},
            {"product": "Mouse", "quantity": 5, "price": 10},
            {"product": "Laptop", "quantity": 1, "price": 100},
            {"product": "Mouse", "quantity": 3, "price": 10}
        ]

        report = generate_sales_report(products)

        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".csv",
            newline="",
            delete=False
        ) as file:
            self.temp_filename = file.name

        sales_analyzer.export_product_ranking_to_csv(
            report,
            self.temp_filename
        )

        with open(
            self.temp_filename,
            mode="r",
            newline=""
        ) as file:
            rows = list(csv.reader(file))

        expected_rows = [
            ["rank", "product", "revenue"],
            ["1", "Laptop", "300"],
            ["2", "Mouse", "80"]
        ]

        self.assertEqual(rows, expected_rows)




    def test_read_products_missing_file(self):
        missing_filename = "file_that_does_not_exist.csv"

        with patch("builtins.print") as mock_print:
            products = read_products(missing_filename)

        self.assertEqual(products, [])
        mock_print.assert_called_once_with(
            f"CSV file not found: {missing_filename}"
        )

    def test_format_sales_report(self):
        report = generate_sales_report(self.products)

        result = sales_analyzer.format_sales_report(report)

        self.assertIn("Total Revenue: ₹ 350", result)
        self.assertIn("Average Revenue: ₹ 175.0", result)
        self.assertIn("Total products: 2", result)
        self.assertIn("Laptop", result)
        self.assertIn("Mouse", result)

    def test_export_sales_report_to_text_file(self):
        report = generate_sales_report(self.products)

        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".txt",
            delete=False
        ) as file:
            self.temp_filename = file.name

        sales_analyzer.export_sales_report(
            report,
            self.temp_filename
        )

        with open(self.temp_filename, "r", encoding="utf-8") as file:
            content = file.read()

        self.assertIn("Total Revenue: ₹ 350", content)
        self.assertIn("Average Revenue: ₹ 175.0", content)
        self.assertIn("Laptop", content)
        self.assertIn("Mouse", content)

    def test_main_exports_report_when_output_filename_is_given(self):
        report = {"test": "report"}

        with patch.object(
            sales_analyzer, "read_products", return_value=self.products
        ), patch.object(
            sales_analyzer, "generate_sales_report", return_value=report
        ), patch.object(
            sales_analyzer, "print_sales_report"
        ), patch.object(
            sales_analyzer, "export_sales_report"
        ) as mock_export, patch(
            "sys.argv",
            ["sales_analyzer.py", "products.csv", "report.txt"]
        ):
            sales_analyzer.main()

        mock_export.assert_called_once_with(report, "report.txt")

    def test_main_exports_ranking_when_ranking_filename_is_given(self):
        report = {"test": "report"}

        with patch.object(
            sales_analyzer, "read_products", return_value=self.products
        ), patch.object(
            sales_analyzer, "generate_sales_report", return_value=report
        ), patch.object(
            sales_analyzer, "print_sales_report"
        ), patch.object(
            sales_analyzer, "export_sales_report"
        ), patch.object(
            sales_analyzer, "export_product_ranking_to_csv"
        ) as mock_export, patch(
            "sys.argv",
            ["sales_analyzer.py", "products.csv", "report.txt", "ranking.csv"]
        ):
            sales_analyzer.main()

        mock_export.assert_called_once_with(report, "ranking.csv")


    def test_read_sales_valid_data(self):
        with tempfile.NamedTemporaryFile(
            mode="w",
            newline="",
            delete=False,
            suffix=".csv"
        ) as file:
            writer = csv.writer(file)
            writer.writerow(["date", "product", "quantity", "price"])
            writer.writerow(["2026-12-01", "Laptop", "2", "100000"])
            filename = file.name

        try:
            result = sales_analyzer.read_sales(filename)

            self.assertEqual(len(result), 1)
            self.assertEqual(result[0]["product"], "Laptop")
            self.assertEqual(result[0]["quantity"], 2)
            self.assertEqual(result[0]["price"], 100000)
            self.assertEqual(result[0]["date"].isoformat(), "2026-12-01")
        finally:
            os.remove(filename)



    def test_read_sales_rejects_zero_quantity(self):
        with tempfile.NamedTemporaryFile(
            mode="w", newline="", delete=False, suffix=".csv"
        ) as file:
            writer = csv.writer(file)
            writer.writerow(["date", "product", "quantity", "price"])
            writer.writerow(["2026-12-01", "Laptop", "0", "100000"])
            filename = file.name

        try:
            result = sales_analyzer.read_sales(filename)
            self.assertEqual(result, [])
        finally:
            os.remove(filename)



    def test_read_sales_skips_invalid_rows(self):
        with tempfile.NamedTemporaryFile(
            mode="w", newline="", delete=False, suffix=".csv"
        ) as file:
            writer = csv.writer(file)
            writer.writerow(["date", "product", "quantity", "price"])
            writer.writerow(["2026-12-01", "Laptop", "2", "100000"])
            writer.writerow(["2026-13-40", "Phone", "1", "50000"])
            writer.writerow(["2026-12-01", "", "1", "500"])
            writer.writerow(["2026-12-01", "Mouse", "", "500"])
            writer.writerow(["2026-12-01", "Keyboard", "2", "abc"])
            writer.writerow(["2026-12-01", "Tablet", "-1", "1000"])
            writer.writerow(["2026-12-01", "Freebie", "1", "0"])
            filename = file.name

        try:
            result = sales_analyzer.read_sales(filename)

            self.assertEqual(len(result), 2)
            self.assertEqual(
                [sale["product"] for sale in result],
                ["Laptop", "Freebie"]
            )
            self.assertEqual(result[1]["price"], 0)
        finally:
            os.remove(filename)



    def test_calculate_daily_revenue(self):
        sales = [
            {"date": datetime(2026, 12, 1).date(),
             "product": "Laptop", "quantity": 2, "price": 100000},
            {"date": datetime(2026, 12, 1).date(),
             "product": "Mouse", "quantity": 3, "price": 500},
            {"date": datetime(2026, 12, 2).date(),
             "product": "Keyboard", "quantity": 2, "price": 1500}
        ]

        result = sales_analyzer.calculate_daily_revenue(sales)

        self.assertEqual(result[datetime(2026, 12, 1).date()], 201500)
        self.assertEqual(result[datetime(2026, 12, 2).date()], 3000)

    def test_find_best_sales_day_empty_data(self):
        result = sales_analyzer.find_best_sales_day({})
        self.assertIsNone(result)

    def test_find_best_sales_day(self):
        daily_revenue = {
            datetime(2026, 12, 1).date(): 201500,
            datetime(2026, 12, 2).date(): 3000,
            datetime(2026, 12, 3).date(): 100000
        }

        result = sales_analyzer.find_best_sales_day(daily_revenue)

        self.assertEqual(result, datetime(2026, 12, 1).date())

    def test_export_daily_summary(self):
        daily_revenue = {
            datetime(2026, 12, 3).date(): 100000,
            datetime(2026, 12, 1).date(): 201500,
            datetime(2026, 12, 2).date(): 3000
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            filename = os.path.join(temp_dir, "daily_summary.csv")

            sales_analyzer.export_daily_summary(daily_revenue, filename)

            with open(filename, "r", newline="") as file:
                reader = csv.DictReader(file)
                rows = list(reader)

        self.assertEqual(reader.fieldnames, ["date", "revenue"])
        self.assertEqual(
            rows,
            [
                {"date": "2026-12-01", "revenue": "201500"},
                {"date": "2026-12-02", "revenue": "3000"},
                {"date": "2026-12-03", "revenue": "100000"}
            ]
        )

    def test_main_with_daily_analysis(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            products_file = os.path.join(temp_dir, "products.csv")
            sales_file = os.path.join(temp_dir, "sales.csv")
            summary_file = os.path.join(temp_dir, "daily_summary.csv")

            with open(products_file, "w", encoding="utf-8") as file:
                file.write("product,quantity,price\nLaptop,2,100000\n")

            with open(sales_file, "w", encoding="utf-8") as file:
                file.write(
                    "date,product,quantity,price\n"
                    "2026-12-01,Laptop,2,100000\n"
                    "2026-12-02,Mouse,3,500\n"
                )

            with patch("sys.argv", [
                "sales_analyzer.py",
                products_file,
                "--daily",
                sales_file,
                summary_file,
            ]):
                sales_analyzer.main()

            with open(summary_file, "r", newline="", encoding="utf-8") as file:
                rows = list(csv.DictReader(file))

            self.assertEqual(
                rows,
                [
                    {"date": "2026-12-01", "revenue": "200000"},
                    {"date": "2026-12-02", "revenue": "1500"},
                ],
            )

    def test_main_with_monthly_analysis(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            products_file = os.path.join(temp_dir, "products.csv")
            sales_file = os.path.join(temp_dir, "sales.csv")
            summary_file = os.path.join(temp_dir, "monthly_summary.csv")

            with open(products_file, "w", encoding="utf-8") as file:
                file.write("product,quantity,price\nLaptop,2,100000\n")

            with open(sales_file, "w", encoding="utf-8") as file:
                file.write(
                    "date,product,quantity,price\n"
                    "2026-10-01,Laptop,2,100\n"
                    "2026-11-01,Laptop,3,100\n"
                    "2026-12-01,Laptop,2,100\n"
                )

            with patch("sys.argv", [
                "sales_analyzer.py",
                products_file,
                "--monthly",
                sales_file,
                summary_file,
            ]):
                with patch("builtins.print") as mock_print:
                    sales_analyzer.main()

            with open(summary_file, "r", newline="", encoding="utf-8") as file:
                rows = list(csv.DictReader(file))

            self.assertEqual(
                rows,
                [
                    {"month": "2026-10", "revenue": "200", "growth_percentage": ""},
                    {"month": "2026-11", "revenue": "300", "growth_percentage": "50.0"},
                    {"month": "2026-12", "revenue": "200", "growth_percentage": "-33.33"},
                ],
            )

            printed_output = "\n".join(
                str(call.args[0])
                for call in mock_print.call_args_list
                if call.args
            )

            self.assertIn("MONTHLY PRODUCT LEADERS", printed_output)
            self.assertIn("2026-10: Laptop - ₹200", printed_output)
            self.assertIn("2026-11: Laptop - ₹300", printed_output)
            self.assertIn("2026-12: Laptop - ₹200", printed_output)

    def test_calculate_monthly_growth(self):
        monthly_revenue = {
            "2026-10": 312500,
            "2026-11": 343500,
            "2026-12": 362500
        }

        result = sales_analyzer.calculate_monthly_growth(monthly_revenue)

        self.assertIsNone(result["2026-10"])
        self.assertAlmostEqual(result["2026-11"], 9.92, places=2)
        self.assertAlmostEqual(result["2026-12"], 5.53, places=2)

    def test_find_best_sales_month(self):
        monthly_revenue = {
            "2026-10": 312500,
            "2026-11": 343500,
            "2026-12": 362500
        }

        result = sales_analyzer.find_best_sales_month(monthly_revenue)

        self.assertEqual(result, "2026-12")

    def test_find_best_sales_month_empty(self):
        result = sales_analyzer.find_best_sales_month({})

        self.assertIsNone(result)

    def test_calculate_monthly_revenue(self):
        sales = sales_analyzer.read_sales("sales.csv")

        result = sales_analyzer.calculate_monthly_revenue(sales)

        self.assertEqual(
            result,
            {
                "2026-10": 312500,
                "2026-11": 343500,
                "2026-12": 362500
            }
        )


    def test_calculate_monthly_product_revenue(self):
        sales = sales_analyzer.read_sales("sales.csv")

        result = sales_analyzer.calculate_monthly_product_revenue(sales)

        expected = {
            "2026-10": {
                "Laptop": 300000,
                "Mouse": 5000,
                "Keyboard": 7500
            },
            "2026-11": {
                "Laptop": 300000,
                "Mouse": 7500,
                "Keyboard": 12000,
                "Monitor": 24000
            },
            "2026-12": {
                "Laptop": 300000,
                "Mouse": 11500,
                "Keyboard": 3000,
                "Monitor": 48000
            }
        }

        self.assertEqual(result, expected)

    def test_export_monthly_summary(self):
        monthly_revenue = {
            "2026-10": 312500,
            "2026-11": 343500,
            "2026-12": 362500
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            filename = os.path.join(temp_dir, "monthly_summary.csv")

            sales_analyzer.export_monthly_summary(monthly_revenue, filename)

            with open(filename, newline="") as file:
                rows = list(csv.reader(file))

        self.assertEqual(rows[0], ["month", "revenue", "growth_percentage"])
        self.assertEqual(rows[1], ["2026-10", "312500", ""])
        self.assertEqual(rows[2][0:2], ["2026-11", "343500"])

    def test_calculate_monthly_revenue_includes_missing_months(self):
        sales = [
        {
            "date": datetime.strptime("2026-10-01", "%Y-%m-%d").date(),
            "product": "Laptop",
            "quantity": 1,
            "price": 100000
        },
        {
            "date": datetime.strptime("2026-12-01", "%Y-%m-%d").date(),
            "product": "Laptop",
            "quantity": 1,
            "price": 50000
        }
    ]

        result = sales_analyzer.calculate_monthly_revenue(sales)

        self.assertEqual(
        result,
        {
            "2026-10": 100000,
            "2026-11": 0,
            "2026-12": 50000
        }
    )


    def test_aggregate_product_sales(self):
        products = [
        {"product": "Laptop", "quantity": 2, "price": 100000},
        {"product": "Mouse", "quantity": 10, "price": 500},
        {"product": "Laptop", "quantity": 1, "price": 100000},
        {"product": "Mouse", "quantity": 5, "price": 500}
    ]
        result = sales_analyzer.aggregate_product_sales(products)

        expected = [
        {"product": "Laptop", "quantity": 3, "revenue": 300000},
        {"product": "Mouse", "quantity": 15, "revenue": 7500}
    ]

        self.assertEqual(result, expected)

    def test_aggregate_product_sales_empty(self):
        self.assertEqual(
            sales_analyzer.aggregate_product_sales([]),
            []
        )

    def test_aggregate_product_sales_single_product(self):
        products = [
            {"product": "Laptop", "quantity": 2, "price": 100000}
        ]

        expected = [
            {"product": "Laptop", "quantity": 2, "revenue": 200000}
        ]

        self.assertEqual(
            sales_analyzer.aggregate_product_sales(products),
            expected
        )

    def test_sort_products_by_revenue_aggregates_repeated_products(self):
        products = [
            {"product": "Laptop", "quantity": 1, "price": 100000},
            {"product": "Mouse", "quantity": 10, "price": 500},
            {"product": "Laptop", "quantity": 2, "price": 100000}
        ]

        expected = [
            ("Laptop", 300000),
            ("Mouse", 5000)
        ]

        self.assertEqual(
            sales_analyzer.sort_products_by_revenue(products),
            expected
        )

    def test_find_best_selling_product_aggregates_repeated_products(self):
        products = [
            {"product": "Laptop", "quantity": 1, "price": 100000},
            {"product": "Mouse", "quantity": 10, "price": 500},
            {"product": "Laptop", "quantity": 2, "price": 100000}
        ]

        expected = {
            "product name": "Laptop",
            "Highest revenue": 300000
        }

        self.assertEqual(
            sales_analyzer.find_best_selling_product(products),
            expected
        )


    def test_find_best_selling_by_quantity_aggregates_repeated_products(self):
        products = [
            {"product": "Laptop", "quantity": 2, "price": 100000},
            {"product": "Mouse", "quantity": 10, "price": 500},
            {"product": "Laptop", "quantity": 3, "price": 100000},
            {"product": "Mouse", "quantity": 5, "price": 500}
        ]

        expected = {
            "product": "Mouse",
            "quantity": 15
        }

        self.assertEqual(
            sales_analyzer.find_best_selling_by_quantity(products),
            expected
        )

    def test_find_top_2_products_by_quantity_aggregates_repeated_products(self):
        products = [
            {"product": "Laptop", "quantity": 6, "price": 100000},
            {"product": "Mouse", "quantity": 10, "price": 500},
            {"product": "Laptop", "quantity": 6, "price": 100000},
            {"product": "Keyboard", "quantity": 9, "price": 1500}
        ]

        expected = ["Laptop", "Mouse"]

        self.assertEqual(
            sales_analyzer.find_top_2_products_by_quantity(products),
            expected
        )

    def test_generate_sales_report_counts_distinct_products(self):
        products = [
            {"product": "Laptop", "quantity": 2, "price": 100000},
            {"product": "Mouse", "quantity": 10, "price": 500},
            {"product": "Laptop", "quantity": 1, "price": 100000},
            {"product": "Mouse", "quantity": 5, "price": 500},
            {"product": "Keyboard", "quantity": 3, "price": 1500}
        ]

        report = sales_analyzer.generate_sales_report(products)

        self.assertEqual(report["total_products"], 3)

    def test_sort_products_by_revenue_ascending(self):
        products = [
            {"product": "Laptop", "quantity": 2, "price": 100},
            {"product": "Mouse", "quantity": 5, "price": 10},
            {"product": "Keyboard", "quantity": 3, "price": 20}
        ]

        expected = [
            ("Mouse", 50),
            ("Keyboard", 60),
            ("Laptop", 200)
        ]

        self.assertEqual(
            sales_analyzer.sort_products_by_revenue(
                products,
                ascending=True
            ),
            expected
        )

    def test_find_bottom_products(self):
        products = [
            {"product": "Laptop", "quantity": 2, "price": 100},
            {"product": "Mouse", "quantity": 5, "price": 10},
            {"product": "Keyboard", "quantity": 3, "price": 20},
            {"product": "Monitor", "quantity": 1, "price": 150}
        ]

        expected = [
            ("Mouse", 50),
            ("Keyboard", 60)
        ]

        self.assertEqual(
            sales_analyzer.find_bottom_products(products, 2),
            expected
        )


    def test_find_bottom_products_aggregates_repeated_products(self):
        products = [
            {"product": "Laptop", "quantity": 1, "price": 100},
            {"product": "Mouse", "quantity": 2, "price": 10},
            {"product": "Laptop", "quantity": 1, "price": 100},
            {"product": "Keyboard", "quantity": 2, "price": 20}
        ]

        expected = [
            ("Mouse", 20),
            ("Keyboard", 40)
        ]

        self.assertEqual(
            sales_analyzer.find_bottom_products(products, 2),
            expected
        )


    def test_find_bottom_products_empty(self):
        self.assertEqual(
            sales_analyzer.find_bottom_products([], 2),
            []
        )


    def test_calculate_monthly_product_revenue_empty(self):
        self.assertEqual(
            sales_analyzer.calculate_monthly_product_revenue([]),
            {}
        )


    def test_calculate_monthly_product_revenue_repeated_product(self):
        sales = [
            {
                "date": datetime.strptime("2026-10-01", "%Y-%m-%d").date(),
                "product": "Laptop",
                "quantity": 2,
                "price": 100
            },
            {
                "date": datetime.strptime("2026-10-15", "%Y-%m-%d").date(),
                "product": "Laptop",
                "quantity": 3,
                "price": 100
            }
        ]

        expected = {
            "2026-10": {
                "Laptop": 500
            }
        }

        self.assertEqual(
            sales_analyzer.calculate_monthly_product_revenue(sales),
            expected
        )

    def test_calculate_monthly_product_revenue_includes_missing_months(self):
        sales = [
            {
                "date": datetime.strptime("2026-10-01", "%Y-%m-%d").date(),
                "product": "Laptop",
                "quantity": 1,
                "price": 100000
            },
            {
                "date": datetime.strptime("2026-12-01", "%Y-%m-%d").date(),
                "product": "Laptop",
                "quantity": 1,
                "price": 50000
            }
        ]

        expected = {
            "2026-10": {"Laptop": 100000},
            "2026-11": {},
            "2026-12": {"Laptop": 50000}
        }

        self.assertEqual(
            sales_analyzer.calculate_monthly_product_revenue(sales),
            expected
        )

    def test_find_top_product_by_month(self):
        monthly_product_revenue = {
        "2026-10": {
            "Laptop": 300000,
            "Mouse": 5000,
            "Keyboard": 7500
        },
        "2026-11": {
            "Laptop": 300000,
            "Mouse": 7500,
            "Keyboard": 12000,
            "Monitor": 24000
        }
    }

        expected = {
        "2026-10": {
            "products": ["Laptop"],
            "revenue": 300000
        },
        "2026-11": {
            "products": ["Laptop"],
            "revenue": 300000
        }
    }

        result = sales_analyzer.find_top_product_by_month(
        monthly_product_revenue
    )

        self.assertEqual(result, expected)

    def test_find_top_product_by_month_handles_ties(self):
        monthly_product_revenue = {
        "2026-10": {
            "Laptop": 300000,
            "Monitor": 300000,
            "Mouse": 5000
        }
    }

        expected = {
        "2026-10": {
            "products": ["Laptop", "Monitor"],
            "revenue": 300000
        }
    }

        result = sales_analyzer.find_top_product_by_month(
        monthly_product_revenue
    )

        self.assertEqual(result, expected)

    def test_find_top_product_by_month_empty_month(self):
        monthly_product_revenue = {
            "2026-10": {},
            "2026-11": {
                "Laptop": 300000
            }
        }

        expected = {
            "2026-10": {
                "products": [],
                "revenue": None
            },
            "2026-11": {
                "products": ["Laptop"],
                "revenue": 300000
            }
        }

        result = sales_analyzer.find_top_product_by_month(
            monthly_product_revenue
        )

        self.assertEqual(result, expected)

    def test_find_top_product_by_month_empty_input(self):
        result = sales_analyzer.find_top_product_by_month({})

        self.assertEqual(result, {})

if __name__ == "__main__":
    unittest.main()
