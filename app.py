import os
import smtplib
from email.message import EmailMessage
from typing import Dict, Any

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

VENUE_DATA: Dict[str, Dict[str, Any]] = {
    "polyarki": {
        "title": "Ресторан «Полярки»",
        "lead": "Встречайте Новый год с видом на зимние Хибины, авторским меню и камерной живой музыкой.",
        "badge": "панорамный вид",
        "photos": [
            "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=900&q=80",
        ],
        "highlights": [
            "Праздничный сет из шести подач от шеф-повара",
            "Живой вокал и инструментальные номера",
            "Теплая встреча с шампанским и десертным столом",
            "Панорамные виды на заснеженные Хибины",
        ],
        "selectValue": "Ресторан Полярки",
    },
    "barbarevich": {
        "title": "Бар «Бар Баревич»",
        "lead": "Энергичная вечеринка с авторскими коктейлями, диджей-сетами и танцами до утра.",
        "badge": "ночной драйв",
        "photos": [
            "https://images.unsplash.com/photo-1514933651103-005eec06c04b?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1514361892635-6e122620e372?auto=format&fit=crop&w=900&q=80",
        ],
        "highlights": [
            "DJ и live-сеты всю новогоднюю ночь",
            "Бар-меню с авторскими коктейлями и закусками",
            "Тематические фотозоны и розыгрыши призов",
            "Отдельные столы для компаний до 12 человек",
        ],
        "selectValue": "Бар Баревич",
    },
    "galo": {
        "title": "Ресторан «ГАЛО»",
        "lead": "Современная северная кухня, сценическое шоу и праздничный декор в сканди-стиле.",
        "badge": "гастрономия",
        "photos": [
            "https://images.unsplash.com/photo-1540189549336-e6e99c3679fe?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=900&q=80",
        ],
        "highlights": [
            "Дегустационный сет с блюдами Севера",
            "Сценическое шоу с артистами и интерактивом",
            "Фирменные десерты и праздничные напитки",
            "Премиальный сервис и отдельные VIP-зоны",
        ],
        "selectValue": "Ресторан ГАЛО",
    },
    "fusion": {
        "title": "Караоке-клуб FUSION",
        "lead": "Новый год в формате караоке-party с любимыми хитами, ведущим и танцевальной программой.",
        "badge": "караоке party",
        "photos": [
            "https://images.unsplash.com/photo-1464375117522-1311d6a5b81b?auto=format&fit=crop&w=900&q=80",
            "https://images.unsplash.com/photo-1540575467063-178a50c2df87?auto=format&fit=crop&w=900&q=80",
        ],
        "highlights": [
            "Профессиональный звук и сценическое освещение",
            "Караоке-баттлы и интерактив от ведущего",
            "Большой выбор напитков и сетов для компаний",
            "Продолжение вечеринки до утра",
        ],
        "selectValue": "Караоке клуб FUSION",
    },
}


def send_email(payload: Dict[str, Any]) -> None:
    smtp_host = os.getenv("SMTP_HOST")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER")
    smtp_password = os.getenv("SMTP_PASSWORD")
    mail_to = os.getenv("MAIL_TO")

    if not (smtp_host and smtp_user and smtp_password and mail_to):
        app.logger.warning("SMTP credentials are not fully configured. Form submission will be logged only.")
        app.logger.info("Lead form submission: %s", payload)
        return

    message = EmailMessage()
    message["Subject"] = "Новая заявка на бронирование Нового года"
    message["From"] = smtp_user
    message["To"] = mail_to

    lines = [
        "Новая заявка на бронирование:",
        f"Площадка: {payload.get('restaurant', 'не указано')}",
        f"Имя: {payload.get('name', 'не указано')}",
        f"Количество гостей: {payload.get('guests', 'не указано')}",
        f"Телефон: {payload.get('phone', 'не указано')}",
        f"Комментарий: {payload.get('comment', 'нет') or 'нет'}",
    ]

    message.set_content("\n".join(lines))

    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.starttls()
        server.login(smtp_user, smtp_password)
        server.send_message(message)


@app.route("/")
def index():
    return render_template(
        "index.html",
        current_year=os.getenv("CURRENT_YEAR") or os.getenv("YEAR") or 2023,
        venue_data=VENUE_DATA,
    )


@app.post("/api/leads")
def create_lead():
    data = request.get_json() or {}

    required_fields = ["restaurant", "name", "guests", "phone"]
    missing_fields = [field for field in required_fields if not data.get(field)]
    if missing_fields:
        return (
            jsonify({"status": "error", "message": "Заполните обязательные поля.", "missing": missing_fields}),
            400,
        )

    send_email(data)
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
