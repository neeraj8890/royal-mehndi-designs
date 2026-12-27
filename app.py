from flask import Flask, render_template, request, jsonify, Response
import time

app = Flask(__name__)

messages = []
active_users = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/manifest.json')
def manifest():
    return jsonify({
        "name": "Mehndi Art Studio",
        "short_name": "Mehndi Studio",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#fff5f5",
        "theme_color": "#800020",
        "icons": [
            {
                "src": "/icon.svg",
                "sizes": "192x192",
                "type": "image/svg+xml"
            },
            {
                "src": "/icon.svg",
                "sizes": "512x512",
                "type": "image/svg+xml"
            }
        ]
    })

@app.route('/sw.js')
def service_worker():
    js = """
    self.addEventListener('install', function(e) { self.skipWaiting(); });
    self.addEventListener('activate', function(e) { return self.clients.claim(); });
    self.addEventListener('fetch', function(event) {});
    self.addEventListener('notificationclick', function(event) {
        event.notification.close();
        event.waitUntil(clients.openWindow('/'));
    });
    """
    return Response(js, mimetype='application/javascript')

@app.route('/icon.svg')
def icon():
    ns = "http://" + "www.w3.org/2000/svg"
    svg = f'''<svg xmlns="{ns}" viewBox="0 0 100 100">
    <rect width="100" height="100" rx="22" fill="#1e293b"/>
    <rect x="20" y="24" width="60" height="40" rx="4" fill="#38bdf8" stroke="#f8fafc" stroke-width="4"/>
    <path d="M12 68 L88 68 L82 76 L18 76 Z" fill="#cbd5e1"/>
    <circle cx="50" cy="44" r="8" fill="#ffffff" opacity="0.8"/>
    </svg>'''
    return Response(svg, mimetype='image/svg+xml')

@app.route('/sync', methods=['POST'])
def sync():
    data = request.json or {}
    user_id = data.get('userId')
    if user_id:
        active_users[user_id] = time.time()
    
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
