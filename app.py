import csv
import os
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

from flask import Flask, jsonify, request
from flask_restx import Api, Resource, fields
from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


class AppRepositoryInterface(ABC):
    @abstractmethod
    def read_csv(self, file_path: str) -> List["AppData"]:
        raise NotImplementedError

    @abstractmethod
    def save_apps(self, apps: List["AppData"]) -> int:
        raise NotImplementedError

    @abstractmethod
    def list_apps(self) -> List["AppData"]:
        raise NotImplementedError

    @abstractmethod
    def get_app_by_id(self, app_id: str) -> Optional["AppData"]:
        raise NotImplementedError


class AppServiceInterface(ABC):
    @abstractmethod
    def load_and_save_apps(self, csv_path: str) -> int:
        raise NotImplementedError

    @abstractmethod
    def get_all_apps(self) -> List["AppData"]:
        raise NotImplementedError

    @abstractmethod
    def get_app(self, app_id: str) -> Optional["AppData"]:
        raise NotImplementedError


class AppControllerInterface(ABC):
    @abstractmethod
    def load_apps(self, csv_path: str) -> dict:
        raise NotImplementedError

    @abstractmethod
    def list_apps(self) -> List[dict]:
        raise NotImplementedError

    @abstractmethod
    def get_app(self, app_id: str) -> Optional[dict]:
        raise NotImplementedError


@dataclass
class AppData:
    app_id: str
    title: str
    developer: str
    category: str
    size_mb: float
    price: float
    currency: str
    rating: float
    has_ads: bool
    in_app_purchases: bool
    release_date: Optional[datetime] = None

    def to_dict(self) -> dict:
        return {
            "app_id": self.app_id,
            "title": self.title,
            "developer": self.developer,
            "category": self.category,
            "size_mb": self.size_mb,
            "price": self.price,
            "currency": self.currency,
            "rating": self.rating,
            "has_ads": self.has_ads,
            "in_app_purchases": self.in_app_purchases,
            "release_date": self.release_date.isoformat() if self.release_date else None,
        }


class AppEntity(db.Model):
    __tablename__ = "apps"

    id = db.Column(db.Integer, primary_key=True)
    app_id = db.Column(db.String(64), nullable=False, unique=True)
    title = db.Column(db.String(256), nullable=False)
    developer = db.Column(db.String(128), nullable=False)
    category = db.Column(db.String(64), nullable=False)
    size_mb = db.Column(db.Float, nullable=False)
    price = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(8), nullable=False)
    rating = db.Column(db.Float, nullable=False)
    has_ads = db.Column(db.Boolean, nullable=False)
    in_app_purchases = db.Column(db.Boolean, nullable=False)
    release_date = db.Column(db.DateTime, nullable=True)


class SqlAlchemyAppRepository(AppRepositoryInterface):
    def __init__(self, session):
        self.session = session

    def read_csv(self, file_path: str) -> List[AppData]:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"CSV file does not exist: {file_path}")

        apps = []
        with open(file_path, newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            for row in reader:
                apps.append(self._parse_row(row))

        return apps

    def save_apps(self, apps: List[AppData]) -> int:
        saved = 0
        for app in apps:
            entity = self.session.query(AppEntity).filter_by(app_id=app.app_id).one_or_none()
            if entity is None:
                entity = AppEntity(app_id=app.app_id)
                self.session.add(entity)

            entity.title = app.title
            entity.developer = app.developer
            entity.category = app.category
            entity.size_mb = app.size_mb
            entity.price = app.price
            entity.currency = app.currency
            entity.rating = app.rating
            entity.has_ads = app.has_ads
            entity.in_app_purchases = app.in_app_purchases
            entity.release_date = app.release_date
            saved += 1

        self.session.commit()
        return saved

    def list_apps(self) -> List[AppData]:
        entities = self.session.query(AppEntity).order_by(AppEntity.app_id).all()
        return [self._entity_to_app_data(entity) for entity in entities]

    def get_app_by_id(self, app_id: str) -> Optional[AppData]:
        entity = self.session.query(AppEntity).filter_by(app_id=app_id).one_or_none()
        if entity is None:
            return None
        return self._entity_to_app_data(entity)

    def _parse_row(self, row: dict) -> AppData:
        release_date = None
        if row.get("release_date"):
            try:
                release_date = datetime.fromisoformat(row["release_date"])
            except ValueError:
                release_date = None

        return AppData(
            app_id=row["app_id"].strip(),
            title=row["title"].strip(),
            developer=row["developer"].strip(),
            category=row["category"].strip(),
            size_mb=float(row["size_mb"] or 0.0),
            price=float(row["price"] or 0.0),
            currency=row["currency"].strip() or "USD",
            rating=float(row["rating"] or 0.0),
            has_ads=row["has_ads"].strip().lower() in {"true", "1", "yes", "y"},
            in_app_purchases=row["in_app_purchases"].strip().lower() in {"true", "1", "yes", "y"},
            release_date=release_date,
        )

    def _entity_to_app_data(self, entity: AppEntity) -> AppData:
        return AppData(
            app_id=entity.app_id,
            title=entity.title,
            developer=entity.developer,
            category=entity.category,
            size_mb=entity.size_mb,
            price=entity.price,
            currency=entity.currency,
            rating=entity.rating,
            has_ads=entity.has_ads,
            in_app_purchases=entity.in_app_purchases,
            release_date=entity.release_date,
        )


class AppService(AppServiceInterface):
    def __init__(self, repository: AppRepositoryInterface):
        self.repository = repository

    def load_and_save_apps(self, csv_path: str) -> int:
        apps = self.repository.read_csv(csv_path)
        self._assert_valid_apps(apps)
        return self.repository.save_apps(apps)

    def get_all_apps(self) -> List[AppData]:
        return self.repository.list_apps()

    def get_app(self, app_id: str) -> Optional[AppData]:
        return self.repository.get_app_by_id(app_id)

    def _assert_valid_apps(self, apps: List[AppData]) -> None:
        if not apps:
            raise ValueError("CSV file contains no valid app rows.")

        for app in apps:
            if not app.app_id:
                raise ValueError("Each app must contain an app_id.")
            if not app.title:
                raise ValueError("Each app must contain a title.")
            if app.size_mb < 0:
                raise ValueError("App size must be non-negative.")
            if app.price < 0:
                raise ValueError("Price must be non-negative.")
            if not 0.0 <= app.rating <= 5.0:
                raise ValueError("Rating must be between 0 and 5.")


class AppController(AppControllerInterface):
    def __init__(self, service: AppServiceInterface):
        self.service = service

    def load_apps(self, csv_path: str) -> dict:
        count = self.service.load_and_save_apps(csv_path)
        return {"message": "Loaded apps successfully", "loaded_count": count}

    def list_apps(self) -> List[dict]:
        return [app.to_dict() for app in self.service.get_all_apps()]

    def get_app(self, app_id: str) -> Optional[dict]:
        app = self.service.get_app(app_id)
        return app.to_dict() if app else None


def create_app(csv_path: str = "data/app_data.csv", database_url: str = "sqlite:///app_store.db") -> Flask:
    flask_app = Flask(__name__)
    flask_app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    flask_app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(flask_app)
    api = Api(
        flask_app,
        version="1.0",
        title="App Store Loader API",
        description="Three-tier application with presentation, business, and data access layers",
        doc="/",
    )

    with flask_app.app_context():
        db.create_all()

    repository = SqlAlchemyAppRepository(db.session)
    service = AppService(repository)
    controller = AppController(service)

    app_model = api.model(
        "App",
        {
            "app_id": fields.String(required=True, description="App unique identifier"),
            "title": fields.String(required=True, description="Application title"),
            "developer": fields.String(required=True, description="Developer name"),
            "category": fields.String(required=True, description="Application category"),
            "size_mb": fields.Float(required=True, description="Application size in megabytes"),
            "price": fields.Float(required=True, description="Application price"),
            "currency": fields.String(required=True, description="Currency code"),
            "rating": fields.Float(required=True, description="Average rating from 0 to 5"),
            "has_ads": fields.Boolean(required=True, description="Whether the app contains advertisements"),
            "in_app_purchases": fields.Boolean(required=True, description="Whether the app has in-app purchases"),
            "release_date": fields.String(required=False, description="Release date in ISO format"),
        },
    )

    @api.route("/health")
    class HealthResource(Resource):
        @api.doc("health")
        def get(self):
            return {"status": "ok", "database": database_url}

    load_model = api.model(
        "LoadRequest",
        {"csv_path": fields.String(required=False, description="Path to CSV file", default=csv_path)},
    )

    @api.route("/apps/load")
    class AppLoadResource(Resource):
        @api.expect(load_model, validate=True)
        @api.response(200, "Apps loaded successfully")
        @api.response(400, "Invalid request or data")
        @api.response(500, "Server error")
        def post(self):
            payload = request.get_json(silent=True) or {}
            request_path = payload.get("csv_path", csv_path)
            try:
                result = controller.load_apps(request_path)
                return result, 200
            except FileNotFoundError as exc:
                api.abort(400, str(exc))
            except ValueError as exc:
                api.abort(400, str(exc))
            except Exception as exc:
                api.abort(500, str(exc))

    @api.route("/apps")
    class AppListResource(Resource):
        @api.marshal_list_with(app_model)
        @api.doc("list_apps")
        def get(self):
            return controller.list_apps(), 200

    @api.route("/apps/<string:app_id>")
    @api.param("app_id", "Application identifier")
    class AppDetailResource(Resource):
        @api.marshal_with(app_model)
        @api.response(404, "App not found")
        def get(self, app_id: str):
            result = controller.get_app(app_id)
            if not result:
                api.abort(404, f"App with id '{app_id}' not found")
            return result, 200

    return flask_app


if __name__ == "__main__":
    default_csv = os.path.join("data", "app_data.csv")
    app = create_app(csv_path=default_csv)
    app.run(host="0.0.0.0", port=6000, debug=True)
