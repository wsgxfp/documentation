from typing import List, Optional

from models import AppEntity, db
from repository import AppRepositoryInterface


class AppService:
    def __init__(self, repository: AppRepositoryInterface):
        self.repository = repository

    def load_from_csv(self, path: str) -> int:
        apps = self.repository.read_csv(path)
        if not apps:
            return 0
        return self.repository.save_apps(apps)

    def list_apps(self) -> List[AppEntity]:
        return self.repository.list_apps()

    def get_app(self, id: int) -> Optional[AppEntity]:
        return self.repository.get_by_id(id)

    def create_app(self, data: dict) -> AppEntity:
        app = AppEntity(**data)
        db.session.add(app)
        db.session.commit()
        return app

    def update_app(self, id: int, data: dict) -> Optional[AppEntity]:
        app = self.get_app(id)
        if not app:
            return None
        for k, v in data.items():
            setattr(app, k, v)
        db.session.commit()
        return app

    def delete_app(self, id: int) -> bool:
        app = self.get_app(id)
        if not app:
            return False
        db.session.delete(app)
        db.session.commit()
        return True
