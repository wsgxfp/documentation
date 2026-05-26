from flask import Blueprint, render_template, request, redirect, url_for, flash

from services import AppService
from repository import SqlAlchemyAppRepository
from models import db

bp = Blueprint('apps', __name__)


def init_controller(app, repository=None):
    repo = repository or SqlAlchemyAppRepository(db.session)
    service = AppService(repo)

    @bp.route('/')
    def index():
        apps = service.list_apps()
        return render_template('list.html', apps=apps)

    @bp.route('/apps')
    def list_apps():
        apps = service.list_apps()
        return render_template('list.html', apps=apps)

    @bp.route('/apps/<int:id>')
    def view_app(id):
        app_obj = service.get_app(id)
        if not app_obj:
            flash('App not found', 'danger')
            return redirect(url_for('apps.list_apps'))
        return render_template('detail.html', app=app_obj)

    @bp.route('/apps/new', methods=('GET', 'POST'))
    def new_app():
        if request.method == 'POST':
            data = _form_to_dict(request.form)
            service.create_app(data)
            return redirect(url_for('apps.list_apps'))
        return render_template('form.html', app=None)

    @bp.route('/apps/<int:id>/edit', methods=('GET', 'POST'))
    def edit_app(id):
        app_obj = service.get_app(id)
        if not app_obj:
            flash('App not found', 'danger')
            return redirect(url_for('apps.list_apps'))
        if request.method == 'POST':
            data = _form_to_dict(request.form)
            service.update_app(id, data)
            return redirect(url_for('apps.view_app', id=id))
        return render_template('form.html', app=app_obj)

    @bp.route('/apps/<int:id>/delete', methods=('POST',))
    def delete_app(id):
        service.delete_app(id)
        return redirect(url_for('apps.list_apps'))

    @bp.route('/apps/load', methods=('POST',))
    def load_apps():
        csv_path = request.form.get('csv_path') or 'data/app_data.csv'
        count = service.load_from_csv(csv_path)
        flash(f'Loaded {count} apps from CSV', 'success')
        return redirect(url_for('apps.list_apps'))

    def _form_to_dict(form):
        return {
            'app_id': form.get('app_id') or '',
            'title': form.get('title') or '',
            'developer': form.get('developer') or '',
            'category': form.get('category') or '',
            'size_mb': float(form.get('size_mb') or 0.0),
            'price': float(form.get('price') or 0.0),
            'currency': form.get('currency') or 'USD',
            'rating': float(form.get('rating') or 0.0),
            'has_ads': form.get('has_ads') == 'on',
            'in_app_purchases': form.get('in_app_purchases') == 'on',
            'release_date': form.get('release_date') or None,
        }

    app.register_blueprint(bp)
