# routes/posts.py
from flask import Blueprint, request, jsonify
from models import db, Post

posts_bp = Blueprint('posts', __name__)

@posts_bp.route('/post', methods=['POST'])
def create_post():
    user_id = request.cookies.get('user_id')
    if not user_id:
        return jsonify({'error': 'Не авторизован'}), 401
    
    content = request.get_json().get('content')
    if not content:
        return jsonify({'error': 'Пустой пост'}), 400
    
    post = Post(content=content, user_id=user_id)
    db.session.add(post)
    db.session.commit()
    return jsonify({'message': 'Пост создан'})

@posts_bp.route('/posts')
def get_posts():
    posts = Post.query.order_by(Post.timestamp.desc()).limit(50).all()
    return jsonify([{
        'id': p.id,
        'content': p.content,
        'user_id': p.user_id,
        'username': p.author.username,
        'timestamp': p.timestamp.isoformat()
    } for p in posts])
