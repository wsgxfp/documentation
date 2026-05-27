import argparse
import json
from typing import List

from repository import SqlAlchemyAppRepository
from output_strategies import build_strategy_from_config


def load_config(path: str = "config.json"):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return {}


def main():
    p = argparse.ArgumentParser(description="Read CSV and output via strategy")
    p.add_argument("--csv", default="data/app_data.csv")
    p.add_argument("--config", default="config.json")
    p.add_argument("--limit", type=int, default=0, help="Limit number of rows to output (0 = all)")
    args = p.parse_args()

    cfg = load_config(args.config)
    strategy = build_strategy_from_config(cfg)

    repo = SqlAlchemyAppRepository(None)
    apps = repo.read_csv(args.csv)
    count = 0
    for app in apps:
        # models.AppEntity has attributes and a to_dict method
        try:
            payload = app.to_dict()
        except Exception:
            # fallback to attribute dict
            payload = {k: getattr(app, k) for k in ['app_id','title','developer','category','size_mb','price','currency','rating','has_ads','in_app_purchases','release_date']}
        strategy.send(payload)
        count += 1
        if args.limit and count >= args.limit:
            break

    print(f"Output {count} rows via strategy: {type(strategy).__name__}")


if __name__ == '__main__':
    main()
