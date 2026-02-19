from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import requests
import json
import os

app = Flask(__name__)
CORS(app)
load_dotenv()
api =  os.getenv("API_KEY")
def get_ai_response(prompt):
    try:
        response = requests.post(
            url="https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api}",
                "Content-Type": "application/json",
            },
            data=json.dumps({
                "model": "deepseek/deepseek-r1-0528:free",
                "messages": [{
                    "role": "user",
                    "content": prompt,
                }],
                "temperature": 0.10
            }),
            timeout=1000
        )
        response.raise_for_status()
        data = response.json()
        
        return data['choices'][0]['message']['content'].strip()
        
    except requests.exceptions.Timeout:
        return "Error: Request timed out"
    except requests.exceptions.RequestException as e:
        return f"Error: {str(e)}"
    except (KeyError, IndexError) as e:
        return f"Error: Unexpected response format - {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"

@app.route('/')
def index():
    return "Welcome to the AI API. Use POST /api/chat with 'message' parameter."


@app.route('/api/chat', methods=['POST', 'GET'])
def chat():
    user_message = None
    data = None
    
    
    if request.is_json:
        data = request.get_json()
        user_message = data.get('message', '')
    else:
        
        user_message = request.form.get('message', '')
        if not user_message:
          
            try:
                data = request.get_json(force=True)
                user_message = data.get('message', '') if data else ''
            except:
                pass
    
   
    if not user_message:
        return jsonify({"error": "No message provided"}), 400
    
   
    ai_response = get_ai_response(user_message)
    
    return jsonify({
        "response": ai_response,
        "user_message": user_message
    })

if __name__ == "__main__":
    app.run(debug=True, port=5000, host='0.0.0.0')