import os
from flask import Flask

from models import db
import controllers


def create_app(database_url: str = 'sqlite:///app_store.db'):
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'devkey')

    db.init_app(app)

    with app.app_context():
        db.create_all()
        controllers.init_controller(app)

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
