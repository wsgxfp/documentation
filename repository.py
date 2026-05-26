import csv
import os
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional

from models import AppEntity, db


class AppRepositoryInterface(ABC):
    @abstractmethod
    def read_csv(self, path: str) -> List[AppEntity]:
        raise NotImplementedError

    @abstractmethod
    def save_apps(self, apps: List[AppEntity]) -> int:
        raise NotImplementedError

    @abstractmethod
    def list_apps(self) -> List[AppEntity]:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, id: int) -> Optional[AppEntity]:
        raise NotImplementedError


class SqlAlchemyAppRepository(AppRepositoryInterface):
    def __init__(self, session):
        self.session = session

    def read_csv(self, path: str):
        if not os.path.exists(path):
            raise FileNotFoundError(path)
        apps = []
        with open(path, newline='') as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                rd = None
                if row.get('release_date'):
                    try:
                        rd = datetime.fromisoformat(row['release_date'])
                    except Exception:
                        rd = None

                app = AppEntity(
                    app_id=row.get('app_id') or '',
                    title=row.get('title') or '',
                    developer=row.get('developer') or '',
                    category=row.get('category') or '',
                    size_mb=float(row.get('size_mb') or 0.0),
                    price=float(row.get('price') or 0.0),
                    currency=row.get('currency') or 'USD',
                    rating=float(row.get('rating') or 0.0),
                    has_ads=str(row.get('has_ads') or 'False').lower() in ('true','1','yes'),
                    in_app_purchases=str(row.get('in_app_purchases') or 'False').lower() in ('true','1','yes'),
                    release_date=rd,
                )
                apps.append(app)
        return apps

    def save_apps(self, apps: List[AppEntity]) -> int:
        count = 0
        for app in apps:
            existing = self.session.query(AppEntity).filter_by(app_id=app.app_id).one_or_none()
            if existing is None:
                self.session.add(app)
            else:
                existing.title = app.title
                existing.developer = app.developer
                existing.category = app.category
                existing.size_mb = app.size_mb
                existing.price = app.price
                existing.currency = app.currency
                existing.rating = app.rating
                existing.has_ads = app.has_ads
                existing.in_app_purchases = app.in_app_purchases
                existing.release_date = app.release_date
            count += 1
        self.session.commit()
        return count

    def list_apps(self):
        return self.session.query(AppEntity).order_by(AppEntity.id).all()

    def get_by_id(self, id: int):
        return self.session.query(AppEntity).get(id)
