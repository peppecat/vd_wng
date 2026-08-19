import os
from flask import Flask
from dotenv import load_dotenv

# Загружаем переменные из .env файла
load_dotenv()

def create_app():
    app = Flask(__name__)
    
    # Базовая конфигурация
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    app.config["ADMIN_PASSWORD"] = os.environ.get("ADMIN_PASSWORD", "admin")
    
    # Telegram настройки
    app.config["TELEGRAM_BOT_TOKEN"] = os.environ.get("TELEGRAM_BOT_TOKEN")
    app.config["TELEGRAM_CHAT_ID"] = os.environ.get("TELEGRAM_CHAT_ID")
    
    # Инициализируем TelegramNotifier если настроен
    if app.config["TELEGRAM_BOT_TOKEN"] and app.config["TELEGRAM_CHAT_ID"]:
        from .telegram_notifier import TelegramNotifier
        app.telegram_notifier = TelegramNotifier(
            app.config["TELEGRAM_BOT_TOKEN"],
            app.config["TELEGRAM_CHAT_ID"]
        )
    else:
        app.telegram_notifier = None

    from .routes import bp
    app.register_blueprint(bp)

    return app