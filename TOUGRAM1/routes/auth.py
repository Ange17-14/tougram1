# routes/auth.py
from flask import Blueprint, request, jsonify, make_response
from models import db, User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'error': 'Заполни все поля'}), 400
    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'Логин уже занят'}), 400

    user = User(username=username, password=password)  # потом заменим на хэш
    db.session.add(user)
    db.session.commit()
    return jsonify({'message': 'Регистрация успешна'})

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    user = User.query.filter_by(username=username, password=password).first()

    if user:
        resp = make_response(jsonify({'message': 'Успешный вход'}))
        resp.set_cookie('user_id', str(user.id), max_age=60*60*24*30)
        return resp
    return jsonify({'error': 'Неверный логин или пароль'}), 401

@auth_bp.route('/logout')
def logout():
    resp = make_response("<script>document.cookie='user_id=;Max-Age=0';location='/'</script>")
    resp.set_cookie('user_id', '', expires=0)
    return resp
