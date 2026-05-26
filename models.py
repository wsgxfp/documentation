from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class AppEntity(db.Model):
    __tablename__ = 'apps'
    id = db.Column(db.Integer, primary_key=True)
    app_id = db.Column(db.String(64), unique=True, nullable=False)
    title = db.Column(db.String(255), nullable=False)
    developer = db.Column(db.String(128), nullable=False)
    category = db.Column(db.String(64), nullable=False)
    size_mb = db.Column(db.Float, nullable=False)
    price = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(8), nullable=False)
    rating = db.Column(db.Float, nullable=False)
    has_ads = db.Column(db.Boolean, nullable=False)
    in_app_purchases = db.Column(db.Boolean, nullable=False)
    release_date = db.Column(db.DateTime, nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'app_id': self.app_id,
            'title': self.title,
            'developer': self.developer,
            'category': self.category,
            'size_mb': self.size_mb,
            'price': self.price,
            'currency': self.currency,
            'rating': self.rating,
            'has_ads': self.has_ads,
            'in_app_purchases': self.in_app_purchases,
            'release_date': self.release_date.isoformat() if self.release_date else None,
        }
