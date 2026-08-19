import requests
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class TelegramNotifier:
    def __init__(self, bot_token, chat_id):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
    
    def send_message(self, text, parse_mode='HTML'):
        """Отправляет сообщение в Telegram чат"""
        try:
            url = f"{self.base_url}/sendMessage"
            payload = {
                'chat_id': self.chat_id,
                'text': text,
                'parse_mode': parse_mode
            }
            
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            
            logger.info("Сообщение успешно отправлено в Telegram")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка отправки в Telegram: {e}")
            return False
    
    def format_answers(self, guest_name, answers):
        """Форматирует ответы для отправки в Telegram"""
        message = f"🎉 <b>Новая анкета от гостя!</b>\n\n"
        message += f"👤 <b>Имя:</b> {guest_name}\n"
        message += f"🕐 <b>Время:</b> {datetime.now().strftime('%d.%m.%Y %H:%M')}\n\n"
        
        # Форматируем ответы
        for key, value in answers.items():
            if key == 'name':
                continue
            
            # Человекочитаемые названия вопросов
            question_labels = {
                'attendance': '📅 Сможете ли присутствовать?',
                'food': '🍽️ Особенности питания',
                'format': '🎭 Предпочтительный формат',
                'important': '💝 Что важнее всего?'
            }
            
            label = question_labels.get(key, key)
            
            if isinstance(value, list):
                # Для множественного выбора
                if value:
                    formatted_value = '\n  • ' + '\n  • '.join(value)
                else:
                    formatted_value = '—'
                message += f"{label}:{formatted_value}\n\n"
            elif value:
                # Для текстовых ответов
                message += f"{label}:\n{value}\n\n"
            else:
                message += f"{label}:\n—\n\n"
        
        return message
    
    def send_answers(self, guest_name, answers):
        """Отправляет ответы гостя в Telegram"""
        message = self.format_answers(guest_name, answers)
        return self.send_message(message)