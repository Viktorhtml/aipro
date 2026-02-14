from flask import Flask, request, jsonify, send_from_directory
import requests
import os

app = Flask(__name__, static_folder='.', static_url_path='')

# Serve HTML file
@app.route('/')
def home():
    return send_from_directory('.', 'ai.html')

# API endpoint for chat
@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    message = data.get('message', '')
    
    if not message:
        return jsonify({'error': 'No message provided'}), 400
    
    try:
        # Call HuggingFace API (free, no key needed)
        response = requests.post(
            "https://api-inference.huggingface.co/models/gpt2",
            headers={"Content-Type": "application/json"},
            json={"inputs": message},
            timeout=10
        )
        
        if response.status_code != 200:
            return jsonify({'error': f'API error: {response.status_code}'}), 500
        
        data = response.json()
        
        # Extract the generated text
        if isinstance(data, list) and len(data) > 0:
            generated_text = data[0].get('generated_text', 'No response')
            # Remove the input message from the response
            if generated_text.startswith(message):
                generated_text = generated_text[len(message):].strip()
            return jsonify({'reply': generated_text})
        
        return jsonify({'reply': 'No response'})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
