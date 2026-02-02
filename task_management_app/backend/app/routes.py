from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import (
    create_access_token, jwt_required, get_jwt_identity
)
from app.models import db, User, Task

api_bp = Blueprint('api', __name__)


# ============= Authentication Routes =============

@api_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()

    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Username and password required'}), 400

    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 409

    user = User(username=data['username'])
    user.set_password(data['password'])

    db.session.add(user)
    db.session.commit()

    current_app.logger.info(f"User registered: {user.username}")
    return jsonify({'message': 'User created', 'user': user.to_dict()}), 201


@api_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Username and password required'}), 400

    user = User.query.filter_by(username=data['username']).first()

    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Invalid credentials'}), 401

    access_token = create_access_token(identity=str(user.id))
    current_app.logger.info(f"User logged in: {user.username}")
    return jsonify({'access_token': access_token, 'user': user.to_dict()}), 200


# ============= Task Routes =============

@api_bp.route('/tasks', methods=['GET'])
@jwt_required()
def get_tasks():
    current_user_id = int(get_jwt_identity())
    status_filter = request.args.get('status')

    query = Task.query.filter_by(owner_id=current_user_id)

    if status_filter:
        query = query.filter_by(status=status_filter)

    tasks = query.all()
    return jsonify([task.to_dict() for task in tasks]), 200


@api_bp.route('/tasks', methods=['POST'])
@jwt_required()
def create_task():
    current_user_id = int(get_jwt_identity())
    data = request.get_json()

    if not data or not data.get('title'):
        return jsonify({'error': 'Title required'}), 400

    task = Task(
        title=data['title'],
        description=data.get('description', ''),
        owner_id=data.get('owner_id', current_user_id),
        status=data.get('status', 'pending')
    )

    db.session.add(task)
    db.session.commit()

    current_app.logger.info(f"Task created: {task.id}")
    return jsonify(task.to_dict()), 201


@api_bp.route('/tasks/<int:task_id>', methods=['GET'])
@jwt_required()
def get_task(task_id):
    task = Task.query.get_or_404(task_id)
    return jsonify(task.to_dict()), 200


@api_bp.route('/tasks/<int:task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    task = Task.query.get_or_404(task_id)
    data = request.get_json()

    if data.get('title'):
        task.title = data['title']
    if data.get('description') is not None:
        task.description = data['description']
    if data.get('status'):
        task.status = data['status']
    if data.get('owner_id'):
        task.owner_id = data['owner_id']

    db.session.commit()
    current_app.logger.info(f"Task updated: {task.id}")
    return jsonify(task.to_dict()), 200


@api_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()

    current_app.logger.info(f"Task deleted: {task_id}")
    return jsonify({'message': 'Task deleted'}), 200


# ============= User Routes =============

@api_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    users = User.query.all()
    return jsonify([user.to_dict() for user in users]), 200


@api_bp.route('/users/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify(user.to_dict()), 200


@api_bp.route('/users/<int:user_id>', methods=['PUT'])
@jwt_required()
def update_user(user_id):
    user = User.query.get_or_404(user_id)
    data = request.get_json()

    if data.get('username'):
        user.username = data['username']
    if data.get('password'):
        user.set_password(data['password'])

    db.session.commit()
    return jsonify(user.to_dict()), 200


@api_bp.route('/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': 'User deleted'}), 200


# ============= Health Check =============

@api_bp.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'}), 200


@api_bp.route('/', methods=['GET'])
def index():
    return jsonify({'message': 'Task Management API', 'version': '1.0.0'}), 200
