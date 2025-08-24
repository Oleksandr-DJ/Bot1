# bot.py — бот з екранними кнопками (Reply Keyboard)
# Працює з python-telegram-bot v21.x

from datetime import datetime
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    Application, CommandHandler, MessageHandler, ContextTypes, filters
)

import os  # ← якщо вгорі файлу вже є import os — другий не додавай

TOKEN = os.environ["TELEGRAM_TOKEN"]  # читаємо токен зі змінної оточення  # ← заміни на свій токен

# Готуємо розкладку кнопок
MAIN_KB = ReplyKeyboardMarkup(
    [["Скажи привіт", "Скільки час?"], ["Хто ти?", "Приховати клавіатуру"]],
    resize_keyboard=True
)

# /start — коротке привітання
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привіт! Я бот з кнопками 🤖 Натисни /menu, щоб показати клавіатуру."
    )

# /menu — показати кнопки
async def menu_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Вибери опцію на клавіатурі 👇",
        reply_markup=MAIN_KB
    )

# /help — підказка
async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Команди:\n"
        "/start — привітання\n"
        "/menu — показати кнопки\n"
        "/help — підказка\n\n"
        "Або натискай кнопки знизу 🙂",
        reply_markup=MAIN_KB
    )

# Обробка натискань (звичайні текстові повідомлення)
async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (update.message.text or "").strip()

    if text == "Скажи привіт":
        await update.message.reply_text("Привієєєт! 👋", reply_markup=MAIN_KB)

    elif text == "Скільки час?":
        now = datetime.now().strftime("%H:%M:%S")
        await update.message.reply_text(f"Зараз {now}", reply_markup=MAIN_KB)

    elif text == "Хто ти?":
        await update.message.reply_text(
            "Я простий бот, якого створив ти! 🤖", reply_markup=MAIN_KB
        )

    elif text == "Приховати клавіатуру":
        await update.message.reply_text(
            "Гаразд, сховав клавіатуру. Натисни /menu, щоб повернути.",
            reply_markup=ReplyKeyboardRemove()
        )

    else:
        # Будь-який інший текст — ехо-відповідь
        await update.message.reply_text(text, reply_markup=MAIN_KB)

def main():
    app = Application.builder().token(TOKEN).build()

    # Команди
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu_cmd))
    app.add_handler(CommandHandler("help", help_cmd))

    # Будь-який текст (не команда) — у наш обробник кнопок
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_buttons))

    print("✅ Бот з кнопками запущений. У чаті натисни /menu.")
    app.run_polling()

if __name__ == "__main__":
    main()
