from flask import Flask, render_template
from flask_socketio import SocketIO, emit

app = Flask(__name__)
app.config['SECRET_KEY'] = 'mehndi_art_2026_secret'
socketio = SocketIO(app, cors_allowed_origins="*", max_http_buffer_size=15000000)

chat_history = []

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('get_history')
def send_history():
    emit('load_history', chat_history)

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
