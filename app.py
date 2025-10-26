from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit, join_room, leave_room
import json
from datetime import datetime
import os
from pathlib import Path

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*", logger=True, engineio_logger=True)

# Ensure chat history directory exists
Path('chat_history').mkdir(exist_ok=True)

# Store active users and their rooms
users = {}
rooms = {}

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('connect')
def handle_connect():
    print('Client connected:', request.sid)

@socketio.on('disconnect')
def handle_disconnect():
    user_id = next((uid for uid, data in users.items() if data['sid'] == request.sid), None)
    if user_id:
        # Remove from all rooms
        for room in users[user_id]['rooms']:
            leave_room(room)
            if room in rooms and user_id in rooms[room]:
                rooms[room].remove(user_id)
                if not rooms[room]:
                    del rooms[room]
        # Notify others
        emit('user_disconnected', {'user_id': user_id}, broadcast=True)
        del users[user_id]

@socketio.on('register')
def handle_register(data):
    user_id = f"{data['name']}_{data['port']}"
    users[user_id] = {
        'name': data['name'],
        'ip': data['ip'],
        'port': data['port'],
        'sid': request.sid,
        'rooms': set()
    }
    # Send current users list to new user
    emit('users_list', {
        'users': [{
            'id': uid,
            'name': udata['name'],
            'ip': udata['ip'],
            'port': udata['port']
        } for uid, udata in users.items() if uid != user_id]
    })
    # Notify others about new user
    emit('user_joined', {
        'user': {
            'id': user_id,
            'name': data['name'],
            'ip': data['ip'],
            'port': data['port']
        }
    }, broadcast=True, include_self=False)

@socketio.on('start_chat')
def handle_start_chat(data):
    user1, user2 = sorted([data['from_user'], data['to_user']])
    room = f"chat_{user1}_{user2}"
    
    # Join room
    join_room(room)
    users[data['from_user']]['rooms'].add(room)
    
    # Add to rooms tracking
    if room not in rooms:
        rooms[room] = set()
    rooms[room].add(data['from_user'])
    
    # Load chat history
    history_file = f"chat_history/{room}.json"
    history = []
    if os.path.exists(history_file):
        try:
            with open(history_file, 'r') as f:
                history = json.load(f)
        except Exception as e:
            print(f"Error loading chat history: {e}")
    
    emit('chat_history', {
        'room': room,
        'with_user': data['to_user'],
        'history': history
    })

@socketio.on('send_message')
def handle_message(data):
    room = data['room']
    message = {
        'from': data['from_user'],
        'text': data['message'],
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    # Save to history
    history_file = f"chat_history/{room}.json"
    history = []
    if os.path.exists(history_file):
        try:
            with open(history_file, 'r') as f:
                history = json.load(f)
        except Exception as e:
            print(f"Error loading chat history: {e}")
    
    history.append(message)
    
    try:
        with open(history_file, 'w') as f:
            json.dump(history, f)
    except Exception as e:
        print(f"Error saving chat history: {e}")
    
    # Broadcast to room
    emit('new_message', message, room=room)

if __name__ == '__main__':
    socketio.run(app, debug=True, port=5000)