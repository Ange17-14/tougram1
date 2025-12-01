# routes/messages.py
from flask import Blueprint, jsonify, request
from models import db, Message
from datetime import datetime

messages_bp = Blueprint('messages', __name__, url_prefix='/msg')

@messages_bp.route('/send', methods=['POST'])
def send():
    user_id = request.cookies.get('user_id')
    data = request.get_json()
    msg = Message(sender_id=user_id, receiver_id=data['to'], content=data['text'])
    db.session.add(msg)
    db.session.commit()
    return jsonify({'ok': True})

@messages_bp.route('/with/<int:friend_id>')
def chat_with(friend_id):
    user_id = request.cookies.get('user_id')
    msgs = Message.query.filter(
        ((Message.sender_id == user_id) & (Message.receiver_id == friend_id)) |
        ((Message.sender_id == friend_id) & (Message.receiver_id == user_id))
    ).order_by(Message.timestamp.asc()).limit(100).all()
    return jsonify([{
        'id': m.id,
        'text': m.content,
        'from': m.sender_id,
        'mine': m.sender_id == int(user_id)
    } for m in msgs])