from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from models import db, Friendship, User

friends_bp = Blueprint('friends', __name__)

# 1. Получить статус дружбы с пользователем
@friends_bp.route('/api/friends/status/<int:user_id>')
@login_required
def friend_status(user_id):
    if user_id == current_user.id:
        return jsonify({"status": "self"})

    friendship = Friendship.query.filter(
        ((Friendship.user_id == current_user.id) & (Friendship.friend_id == user_id)) |
        ((Friendship.user_id == user_id) & (Friendship.friend_id == current_user.id))
    ).first()

    if not friendship:
        return jsonify({"status": "none"})
    return jsonify({"status": friendship.status})  # pending / accepted


# 2. Добавить в друзья
@friends_bp.route('/api/friends/add/<int:user_id>', methods=['POST'])
@login_required
def add_friend(user_id):
    if user_id == current_user.id:
        return jsonify({"error": "Нельзя добавить себя"}), 400

    exists = Friendship.query.filter(
        ((Friendship.user_id == current_user.id) & (Friendship.friend_id == user_id)) |
        ((Friendship.user_id == user_id) & (Friendship.friend_id == current_user.id))
    ).first()

    if exists:
        return jsonify({"error": "Заявка уже существует"}), 400

    db.session.add(Friendship(user_id=current_user.id, friend_id=user_id))
    db.session.commit()
    return jsonify({"success": True, "message": "Заявка отправлена"})


# 3. Принять заявку
@friends_bp.route('/api/friends/accept/<int:user_id>', methods=['POST'])
@login_required
def accept_friend(user_id):
    req = Friendship.query.filter_by(user_id=user_id, friend_id=current_user.id, status='pending').first_or_404()
    req.status = 'accepted'
    db.session.commit()
    return jsonify({"success": True})


# 4. Отклонить / Удалить из друзей
@friends_bp.route('/api/friends/remove/<int:user_id>', methods=['POST'])
@login_required
def remove_friend(user_id):
    friendship = Friendship.query.filter(
        ((Friendship.user_id == current_user.id) & (Friendship.friend_id == user_id)) |
        ((Friendship.user_id == user_id) & (Friendship.friend_id == current_user.id))
    ).first_or_404()
    db.session.delete(friendship)
    db.session.commit()
    return jsonify({"success": True})
