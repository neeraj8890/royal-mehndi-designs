from flask import Flask, render_template, request, jsonify
import time

app = Flask(__name__)

messages = []
active_users = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/sync', methods=['POST'])
def sync():
    data = request.json or {}
    user_id = data.get('userId')
    if user_id:
        active_users[user_id] = time.time()
    
    # Jo 5 second se zyada inactive hain unhe hata dein
    now = time.time()
    online_count = sum(1 for t in active_users.values() if now - t < 5)
    
    return jsonify({
        'messages': messages,
        'online': online_count
    })

@app.route('/send', methods=['POST'])
def send():
    data = request.json
    if data:
        messages.append(data)
        if len(messages) > 50:
            messages.pop(0)
    return jsonify({'status': 'ok'})

@app.route('/clear', methods=['POST'])
def clear():
    messages.clear()
    return jsonify({'status': 'cleared'})

if __name__ == '__main__':
    app.run(debug=True)
