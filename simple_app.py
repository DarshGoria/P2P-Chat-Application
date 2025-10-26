from flask import Flask, render_template, request, send_from_directory
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'
app.config['CHAT_HISTORY'] = 'chat_history'

# Ensure chat history directory exists
if not os.path.exists(app.config['CHAT_HISTORY']):
    os.makedirs(app.config['CHAT_HISTORY'])

@app.route('/')
def index():
    return render_template('webrtc.html')

@app.route('/chat_history/<room>')
def get_chat_history(room):
    try:
        history_file = os.path.join(app.config['CHAT_HISTORY'], f'{room}.json')
        if os.path.exists(history_file):
            return send_from_directory(app.config['CHAT_HISTORY'], f'{room}.json')
        return {'messages': []}
    except Exception as e:
        print(f"Error getting chat history: {e}")
        return {'messages': []}

if __name__ == '__main__':
    app.run(debug=True, port=5000)