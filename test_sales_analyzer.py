import unittest
import tempfile
import os
import csv
import sales_analyzer
from unittest.mock import patch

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

if __name__ == "__main__":
    unittest.main()
