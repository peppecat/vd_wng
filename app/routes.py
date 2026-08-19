from functools import wraps
from flask import (
    Blueprint, render_template, request, redirect, url_for,
    session, current_app, flash
)
from .storage import add_response, get_responses
import threading
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bp = Blueprint("main", __name__)

QUESTIONS = [
    {
        "id": "name",
        "label": "Ваше Имя и Фамилия?",
        "type": "text",
        "placeholder": "Свободный ответ",
        "required": True,
    },
    {
        "id": "attendance",
        "label": "Сможете ли присутствовать на нашей росписи?",
        "type": "radio",
        "options": [
            "Да, буду!",
            "К сожалению, не смогу..",
            "Пока не знаю, сообщу позже",
        ],
        "required": True,
    },
    {
        "id": "food",
        "label": "Есть ли какие-то особенности по питанию?",
        "type": "textarea",
        "placeholder": "Аллергии, непереносимость, вегетарианство или другие особенности…",
        "required": False,
    },
    {
        "id": "format",
        "label": "Какой формат Вам больше всего нравится?",
        "type": "radio",
        "options": [
            "Спокойный и уютный.",
            "Весёлый и шумный",
            "Мне все равно, главное вместе!",
        ],
        "required": True,
    },
    {
        "id": "important",
        "label": "Что для Вас важнее всего в этот день?",
        "type": "checkbox",
        "options": [
            "Атмосфера",
            "Еда",
            "Музыка и танцы",
            "Общение",
            "Красивые фотографии",
            "Просто провести день с Вами",
        ],
        "required": True,
    },
]


def async_send_to_telegram(app, guest_name, answers):
    """Асинхронная отправка ответов в Telegram"""
    try:
        with app.app_context():
            if hasattr(app, 'telegram_notifier') and app.telegram_notifier:
                logger.info(f"Отправка ответов гостя {guest_name} в Telegram...")
                success = app.telegram_notifier.send_answers(guest_name, answers)
                if success:
                    logger.info(f"Ответы гостя {guest_name} успешно отправлены в Telegram")
                else:
                    logger.error(f"Ошибка отправки ответов гостя {guest_name} в Telegram")
            else:
                logger.warning("Telegram notifier не настроен")
    except Exception as e:
        logger.error(f"Ошибка при отправке в Telegram: {e}")


@bp.get("/")
def intro():
    session.clear()
    return render_template("intro.html")


@bp.route("/questions", methods=["GET", "POST"])
def questions():
    if request.method == "POST":
        logger.info("Получен POST запрос на /questions")
        logger.debug(f"Form data: {request.form}")
        
        answers = {}
        
        # Проверяем все обязательные поля
        for q in QUESTIONS:
            if q["type"] == "checkbox":
                value = request.form.getlist(q["id"])
                value = [item.strip() for item in value if item.strip()]
                
                if q.get("required") and not value:
                    logger.warning(f"Отсутствует обязательное поле: {q['id']}")
                    flash(
                        "Пожалуйста, ответьте на все обязательные вопросы.",
                        "error"
                    )
                    return render_template(
                        "questions.html",
                        questions=QUESTIONS
                    )
                
                answers[q["id"]] = value
                logger.debug(f"Checkbox {q['id']}: {value}")
                
            else:
                value = request.form.get(q["id"], "").strip()
                
                if q.get("required") and not value:
                    logger.warning(f"Отсутствует обязательное поле: {q['id']}")
                    flash(
                        "Пожалуйста, ответьте на все обязательные вопросы.",
                        "error"
                    )
                    return render_template(
                        "questions.html",
                        questions=QUESTIONS
                    )
                
                answers[q["id"]] = value
                logger.debug(f"Field {q['id']}: {value}")
        
        # Сохраняем ответы
        guest_name = answers.get("name", "Гость")
        logger.info(f"Сохранение ответов для: {guest_name}")
        
        try:
            add_response(guest_name, answers)
            logger.info(f"Ответы для {guest_name} успешно сохранены")
        except Exception as e:
            logger.error(f"Ошибка сохранения ответов: {e}")
            flash("Произошла ошибка при сохранении. Попробуйте еще раз.", "error")
            return render_template(
                "questions.html",
                questions=QUESTIONS
            )
        
        # Асинхронно отправляем в Telegram
        if current_app.config.get("TELEGRAM_BOT_TOKEN") and current_app.config.get("TELEGRAM_CHAT_ID"):
            logger.info(f"Запуск асинхронной отправки в Telegram для {guest_name}")
            thread = threading.Thread(
                target=async_send_to_telegram,
                args=(current_app._get_current_object(), guest_name, answers)
            )
            thread.daemon = True
            thread.start()
        else:
            logger.warning("Telegram не настроен, пропускаем отправку")
        
        # Перенаправляем на страницу благодарности
        logger.info(f"Перенаправление на страницу благодарности для {guest_name}")
        return redirect(url_for("main.thanks"))
    
    # GET запрос - показываем форму
    logger.debug("Отображение формы вопросов")
    return render_template(
        "questions.html",
        questions=QUESTIONS
    )


@bp.get("/thanks")
def thanks():
    return render_template("thanks.html")


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin_authenticated"):
            return redirect(url_for("main.admin_login"))
        return view(*args, **kwargs)
    
    return wrapped


@bp.route("/admin", methods=["GET", "POST"])
def admin_login():
    if session.get("admin_authenticated"):
        return redirect(url_for("main.admin_dashboard"))
    
    if request.method == "POST":
        password = request.form.get("password", "")
        
        logger.debug(f"Попытка входа в админку с IP: {request.remote_addr}")
        
        if password == current_app.config["ADMIN_PASSWORD"]:
            session["admin_authenticated"] = True
            logger.info(f"Успешный вход в админку с IP: {request.remote_addr}")
            return redirect(url_for("main.admin_dashboard"))
        
        logger.warning(f"Неудачная попытка входа в админку с IP: {request.remote_addr}")
        flash("Неверный пароль.", "error")
    
    return render_template("admin_login.html")


@bp.get("/admin/dashboard")
@admin_required
def admin_dashboard():
    responses = list(reversed(get_responses()))
    logger.info(f"Загрузка админ-панели. Всего ответов: {len(responses)}")
    return render_template(
        "admin_dashboard.html",
        responses=responses
    )


@bp.post("/admin/logout")
def admin_logout():
    session.pop("admin_authenticated", None)
    logger.info("Выход из админ-панели")
    return redirect(url_for("main.admin_login"))