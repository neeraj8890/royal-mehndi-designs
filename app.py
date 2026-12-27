import os
import json
import sqlite3
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_socketio import SocketIO, emit
from werkzeug.utils import secure_filename
from pywebpush import webpush, WebPushException

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret_mehndi_key_99'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
socketio = SocketIO(app, cors_allowed_origins="*")

VAPID_PUBLIC_KEY = "BNbJie9sGdRY_zU0YOeu_9ivetGqry0N1f6zniKAzccLWASctjG78tSnXERtV0Jxmeq-ZlZ7SS5BfinPgVXLaF4"
VAPID_PRIVATE_KEY = "YqG8nuWDZuEZHKCD73PYwfrNUFbmVE_5DXUwz3KAEFA"
VAPID_CLAIMS = {"sub": "mailto:neerajsingh02005@gmail.com"}

DB_NAME = "chat_history.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL,
                    msg_type TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS subscriptions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sub_json TEXT UNIQUE NOT NULL
                )''')
    conn.commit()
    conn.close()

init_db()

def send_push_notification(title, body):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, sub_json FROM subscriptions")
    rows = c.fetchall()
    
    for row_id, sub_str in rows:
        try:
            sub_info = json.loads(sub_str)
            webpush(
                subscription_info=sub_info,
                data=json.dumps({"title": title, "body": body}),
                vapid_private_key=VAPID_PRIVATE_KEY,
                vapid_claims=VAPID_CLAIMS
            )
        except WebPushException as ex:
            print("Push failed:", ex)
            if ex.response is not None and (ex.response.status_code == 404 or ex.response.status_code == 410):
                c.execute("DELETE FROM subscriptions WHERE id = ?", (row_id,))
                conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/sw.js')
def service_worker():
    return send_from_directory('static', 'sw.js', mimetype='application/javascript')

@app.route('/subscribe', methods=['POST'])
def subscribe():
    sub_info = request.get_json()
    sub_str = json.dumps(sub_info)
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO subscriptions (sub_json) VALUES (?)", (sub_str,))
    conn.commit()
    conn.close()
    return jsonify({"status": "success"}), 201

@app.route('/history')
def get_history():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT username, msg_type, content FROM messages ORDER BY id ASC")
    rows = c.fetchall()
    conn.close()
    history = [{"username": r[0], "type": r[1], "content": r[2]} for r in rows]
    return jsonify(history)

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file"}), 400
    file = request.files['file']
    username = request.form.get('username', 'User')
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    
    file_url = f"/static/uploads/{filename}"
    
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO messages (username, msg_type, content) VALUES (?, ?, ?)", 
              (username, 'image', file_url))
    conn.commit()
    conn.close()
    
    socketio.emit('receive_message', {
        'username': username,
        'type': 'image',
        'content': file_url
    })
    
    send_push_notification(f"{username}", "📷 नई फोटो भेजी है")
    return jsonify({"url": file_url})

@socketio.on('send_message')
def handle_message(data):
    username = data.get('username', 'User')
    message = data.get('message', '')
    
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO messages (username, msg_type, content) VALUES (?, ?, ?)", 
              (username, 'text', message))
    conn.commit()
    conn.close()
    
    emit('receive_message', {
        'username': username,
        'type': 'text',
        'content': message
    }, broadcast=True)
    
    send_push_notification(f"{username}", message)

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    socketio.run(app, host='0.0.0.0', port=port)
