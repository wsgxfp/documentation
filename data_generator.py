import argparse
import csv
import os
import random
from datetime import date, timedelta


class DataFileGenerator:
    def __init__(self, output_path: str, rows: int = 1200):
        self.output_path = output_path
        self.rows = max(rows, 1000)

    def generate(self) -> str:
        directory = os.path.dirname(self.output_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)

        with open(self.output_path, mode="w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow([
                "app_id",
                "title",
                "developer",
                "category",
                "size_mb",
                "price",
                "currency",
                "rating",
                "has_ads",
                "in_app_purchases",
                "release_date",
            ])

            for index in range(1, self.rows + 1):
                row = self._build_row(index)
                writer.writerow(row)

        return self.output_path

    def _build_row(self, index: int) -> list:
        categories = [
            "Productivity",
            "Games",
            "Education",
            "Entertainment",
            "Health",
            "Lifestyle",
            "Travel",
            "Utilities",
            "Finance",
            "Photography",
        ]

        developers = [
            "Autumn Byte",
            "Blue Orbit Labs",
            "Crimson Turtle",
            "Delta Logic",
            "Echo Studio",
            "Frost Nova",
            "Glow Apps",
            "Horizon Code",
            "Ivyworks",
            "Jetset Soft",
        ]

        title_prefix = [
            "Atlas",
            "Beacon",
            "Canvas",
            "Delta",
            "Eclipse",
            "Flux",
            "Galaxy",
            "Harbor",
            "Insight",
            "Journey",
        ]

        title_suffix = [
            "Planner",
            "Runner",
            "Guard",
            "Pulse",
            "Studio",
            "Cloud",
            "Vault",
            "Buddy",
            "Quest",
            "Flow",
        ]

        category = random.choice(categories)
        developer = random.choice(developers)
        title = f"{random.choice(title_prefix)} {random.choice(title_suffix)}"
        size_mb = round(random.uniform(5.0, 350.0), 2)
        price = round(random.choice([0.0, 0.99, 1.99, 2.99, 4.99, 9.99, 14.99]), 2)
        currency = "USD"
        rating = round(random.uniform(1.0, 5.0), 2)
        has_ads = random.choice([True, False])
        in_app_purchases = random.choice([True, False])
        release_date = self._build_release_date(index)
        app_id = f"app_{index:04d}"

        return [
            app_id,
            title,
            developer,
            category,
            f"{size_mb:.2f}",
            f"{price:.2f}",
            currency,
            f"{rating:.2f}",
            str(has_ads),
            str(in_app_purchases),
            release_date,
        ]

    def _build_release_date(self, index: int) -> str:
        base_date = date(2020, 1, 1)
        delta_days = index % 1500
        generated_date = base_date + timedelta(days=delta_days)
        return generated_date.isoformat()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a CSV data file for the Flask application.")
    parser.add_argument(
        "--output",
        default="data/app_data.csv",
        help="Path to the output CSV file.",
    )
    parser.add_argument(
        "--rows",
        type=int,
        default=1200,
        help="Number of data rows to generate (minimum 1000).",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    generator = DataFileGenerator(output_path=args.output, rows=args.rows)
    output_path = generator.generate()
    print(f"Generated CSV data file at: {output_path} ({generator.rows} rows)")
