# app.py
from flask import Flask, render_template, request, make_response
from config import Config
from models import db, User
from routes.auth import auth_bp
from routes.posts import posts_bp
from routes.friends import friends_bp
from routes.messages import messages_bp
from datetime import datetime
import os

def create_app():
    app = Flask(__name__, 
                static_folder='static',
                template_folder='templates')  # ← явно указали папки
    
    app.config.from_object(Config)
    db.init_app(app)

    # Регистрация маршрутов
    app.register_blueprint(auth_bp)
    app.register_blueprint(posts_bp)
    app.register_blueprint(friends_bp)
    app.register_blueprint(messages_bp)

    # Обновление времени активности
    @app.before_request
    def update_last_seen():
        user_id = request.cookies.get('user_id')
        if user_id:
            user = User.query.get(user_id)
            if user:
                user.last_seen = datetime.utcnow()
                db.session.commit()

    @app.route('/')
    def index():
        user_id = request.cookies.get('user_id')
        user = User.query.get(user_id) if user_id else None
        
        # ← ВАЖНО: эта строчка покажет в терминале, нашёл ли файл
        print("Пытаюсь отдать index.html... найден:", os.path.exists('templates/index.html'))
        
        return render_template('index.html', user=user)

    with app.app_context():
        db.create_all()

    return app
if __name__ == '__main__':
    create_app().run(debug=True, port=5000)
    
    