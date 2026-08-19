import json
import os
from datetime import datetime

STORAGE_FILE = 'responses.json'

def add_response(guest_name, answers):
    """Добавляет ответ гостя в хранилище"""
    responses = get_responses()
    
    # Создаем структуру ответа
    response = {
        'id': len(responses) + 1,
        'name': guest_name,
        'created_at': datetime.now().isoformat(),
        'answers': answers
    }
    
    responses.append(response)
    
    with open(STORAGE_FILE, 'w', encoding='utf-8') as f:
        json.dump(responses, f, ensure_ascii=False, indent=2)
    
    return response

def get_responses():
    """Получает все ответы из хранилища"""
    if not os.path.exists(STORAGE_FILE):
        return []
    
    try:
        with open(STORAGE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return []