from flask import Flask, render_template
from flask_socketio import SocketIO, emit

app = Flask(__name__)
app.config['SECRET_KEY'] = 'mehndi_art_2026_secret'
socketio = SocketIO(app, cors_allowed_origins="*", max_http_buffer_size=15000000)

chat_history = []
active_users = 0

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('user_entered')
def handle_enter():
    global active_users
    active_users += 1
    emit('load_history', chat_history)
    emit('user_count', active_users, broadcast=True)

@socketio.on('user_left')
def handle_leave():
    global active_users
    if active_users > 0:
        active_users -= 1
    emit('user_count', active_users, broadcast=True)

@socketio.on('disconnect')
def handle_disconnect():
    global active_users
    if active_users > 0:
        active_users -= 1
    emit('user_count', active_users, broadcast=True)

@socketio.on('send_message')
def handle_message(data):
    chat_history.append(data)
    if len(chat_history) > 50:
        chat_history.pop(0)
    emit('receive_message', data, broadcast=True, include_self=False)

@socketio.on('clear_chat')
def handle_clear():
    chat_history.clear()
    emit('chat_cleared', broadcast=True)

if __name__ == '__main__':
    socketio.run(app, debug=True)
