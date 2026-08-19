# Wedding Questionnaire — Flask

Небольшой сайт-опросник перед свадьбой на Flask.

## Страницы

1. `/` — вступление и цель опросника
2. `/candidate` — имя кандидата
3. `/questions` — вопросы
4. `/thanks` — благодарность после отправки
5. `/admin` — админка с ответами

Ответы сохраняются в `data/responses.json`.

## Запуск

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

pip install -r requirements.txt
```

Задайте переменные окружения:

```bash
# macOS/Linux
export SECRET_KEY="change-this-secret"
export ADMIN_PASSWORD="your-password"

# Windows PowerShell
$env:SECRET_KEY="change-this-secret"
$env:ADMIN_PASSWORD="your-password"
```

Затем:

```bash
python run.py
```

Откройте http://127.0.0.1:5000

Админка: http://127.0.0.1:5000/admin

## Важно

Для продакшена используйте HTTPS, настоящий сервер WSGI и более надежную авторизацию администратора.
