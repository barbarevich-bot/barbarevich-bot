import os

from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup,
    ReplyKeyboardMarkup, KeyboardButton, InputFile
)
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters
)
from datetime import datetime

user_data = {}

main_reply_keyboard = ReplyKeyboardMarkup([
    ["🍻 Меню", "📊 События"],
    ["🚚 Доставка", "💰 Промокод"]
], resize_keyboard=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_data[chat_id] = {}
    await update.message.reply_text(
        "👋 Привет, давай знакомиться!\nЯ — *Дух того самого Бармена из Баревича*. Как тебя зовут?",
        parse_mode='Markdown'
    )

async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_data.setdefault(chat_id, {})['name'] = update.message.text
    phone_button = ReplyKeyboardMarkup(
        [[KeyboardButton("✉️ Отправить номер", request_contact=True)]],
        resize_keyboard=True, one_time_keyboard=True
    )
    await update.message.reply_text(
        f"Круто, {user_data[chat_id]['name']}! А теперь поделись номером телефона:",
        reply_markup=phone_button
    )

async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_data.setdefault(chat_id, {})['phone'] = update.message.contact.phone_number

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("Да", callback_data='age_yes')],
        [InlineKeyboardButton("Нет", callback_data='age_no')]
    ])
    await update.message.reply_text("Тебе уже есть 18 лет?", reply_markup=keyboard)

async def show_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🍻 Меню бара", callback_data='menu')],
        [InlineKeyboardButton("📊 Что происходит", callback_data='events')],
        [InlineKeyboardButton("🚚 Заказать доставку", callback_data='delivery')],
        [InlineKeyboardButton("💰 Твой промокод", callback_data='promo')],
    ])
    if update.message:
        await update.message.reply_text("Выбирай, чем могу быть полезен:", reply_markup=keyboard)
    elif update.callback_query:
        await update.callback_query.message.reply_text("Выбирай, чем могу быть полезен:", reply_markup=keyboard)

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == 'age_yes':
        await query.edit_message_text("Добро пожаловать во взрослую жизнь!")
        await query.message.reply_text("Вот главное меню:", reply_markup=main_reply_keyboard)
        await show_main_menu(update, context)

    elif data == 'age_no':
        await query.edit_message_text(
            "Ой, малыш! А где родители? Давай поиграем?",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("👶 Поиграть в змейку", url="https://playsnake.org/")]
            ])
        )

    elif data == 'menu':
        await query.edit_message_text(
            "Выбери город:",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("Кировск", callback_data='menu_kirovsk')],
                [InlineKeyboardButton("Апатиты", callback_data='menu_apatity')],
                [InlineKeyboardButton("🏠 В главное меню", callback_data='back')]
            ])
        )

    elif data in ['menu_kirovsk', 'menu_apatity']:
        city = "Кировск" if data == 'menu_kirovsk' else "Апатиты"
        await query.edit_message_text(
            f"Меню для города {city}:",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🌟 Шедевры кухни", callback_data=data + '_food')],
                [InlineKeyboardButton("💎 Алмазы Бармена", callback_data=data + '_cocktails')],
                [InlineKeyboardButton("🍺 Свежевшее пиво", callback_data=data + '_draft')],
                [InlineKeyboardButton("🍾 Баночки и бутылочки", callback_data=data + '_bottles')],
                [InlineKeyboardButton("🏠 В главное меню", callback_data='back')]
            ])
        )

    elif '_food' in data:
        await query.message.reply_text("📄 Полное меню: [Скачать PDF](https://ваш_сайт/БарБаревич_Шедевры_Кухни.pdf)", parse_mode="Markdown")
        await query.message.reply_text("🏠 Вернуться в главное меню", reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🏠 В главное меню", callback_data='back')]
        ]))

    elif '_cocktails' in data:
        await query.edit_message_text("Раздел: Алмазы Бармена. Подробнее: barbarevich.ru/menu",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 В главное меню", callback_data='back')]]))

    elif '_draft' in data:
        await query.edit_message_text("Раздел: Свежевшее пиво. Подробнее: barbarevich.ru/menu",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 В главное меню", callback_data='back')]]))

    elif '_bottles' in data:
        await query.edit_message_text("Раздел: Баночки и бутылочки. Подробнее: barbarevich.ru/menu",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 В главное меню", callback_data='back')]]))

    elif data == 'events':
        await query.edit_message_text(
            "На этой неделе:\n- Вторник: Квиз\n- Четверг: Стендап\n- Суббота: DJ сет",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 В главное меню", callback_data='back')]])
        )

    elif data == 'delivery':
        await query.edit_message_text(
            "🚚 Заказать доставку можно здесь:\nbarbarevich.ru/delivery",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 В главное меню", callback_data='back')]])
        )

    elif data == 'promo':
        await query.edit_message_text(
            "💰 Твой персональный промокод: BAR2025\nПокажи его бармену и получи подарок!",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 В главное меню", callback_data='back')]])
        )

    elif data == 'back':
        await show_main_menu(update, context)

def build_application():
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN in the hosting service's secret settings.")
    return ApplicationBuilder().token(token).build()


app = build_application()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, get_name))
app.add_handler(MessageHandler(filters.CONTACT, get_phone))
app.add_handler(CallbackQueryHandler(button))
app.run_polling()
