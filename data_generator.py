import argparse
import csv
import os
import random
from datetime import date, timedelta


class DataFileGenerator:
    def __init__(self, output_path: str, rows: int = 1200):
        self.output_path = output_path
        self.rows = max(1000, rows)

    def generate(self) -> str:
        os.makedirs(os.path.dirname(self.output_path), exist_ok=True)
        with open(self.output_path, 'w', newline='', encoding='utf-8') as fh:
            writer = csv.writer(fh)
            writer.writerow(['app_id','title','developer','category','size_mb','price','currency','rating','has_ads','in_app_purchases','release_date'])
            for i in range(1, self.rows+1):
                writer.writerow(self._build_row(i))
        return self.output_path

    def _build_row(self, i: int):
        prefixes = ['Atlas','Beacon','Canvas','Delta','Eclipse','Flux','Galaxy','Harbor','Insight','Journey']
        suffixes = ['Planner','Runner','Guard','Pulse','Studio','Cloud','Vault','Buddy','Quest','Flow']
        developers = ['Autumn Byte','Blue Orbit Labs','Crimson Turtle','Delta Logic','Echo Studio']
        categories = ['Productivity','Games','Education','Entertainment','Health']
        title = f"{random.choice(prefixes)} {random.choice(suffixes)}"
        developer = random.choice(developers)
        category = random.choice(categories)
        size_mb = round(random.uniform(5.0, 350.0),2)
        price = round(random.choice([0.0,0.99,1.99,2.99,4.99,9.99]),2)
        currency = 'USD'
        rating = round(random.uniform(1.0,5.0),2)
        has_ads = random.choice(['True','False'])
        in_app = random.choice(['True','False'])
        release = (date(2020,1,1) + timedelta(days=i%1500)).isoformat()
        app_id = f'app_{i:04d}'
        return [app_id,title,developer,category,f"{size_mb:.2f}",f"{price:.2f}",currency,f"{rating:.2f}",has_ads,in_app,release]


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--output', default='data/app_data.csv')
    p.add_argument('--rows', type=int, default=1200)
    return p.parse_args()


if __name__ == '__main__':
    args = parse_args()
    g = DataFileGenerator(args.output, args.rows)
    path = g.generate()
    print('Generated', path)
