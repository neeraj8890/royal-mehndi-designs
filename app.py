from flask import Flask, render_template
from flask_socketio import SocketIO, emit

app = Flask(__name__)
app.config['SECRET_KEY'] = 'mehndi_secret_key_2026'
socketio = SocketIO(app, cors_allowed_origins="*", max_http_buffer_size=15000000)

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('send_message')
def handle_message(data):
    emit('receive_message', data, broadcast=True, include_self=False)

if __name__ == '__main__':
    socketio.run(app, debug=True)
