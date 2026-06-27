# bot.py — бот з екранними кнопками (Reply Keyboard) та дистанційним керуванням
# Працює з python-telegram-bot v21.x

from datetime import datetime
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    Application, CommandHandler, MessageHandler, ContextTypes, filters
)

import os

TOKEN = os.environ["TELEGRAM_TOKEN"]
# Telegram user ID адміністратора — встановіть змінну оточення ADMIN_ID
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))

# Готуємо розкладку кнопок
MAIN_KB = ReplyKeyboardMarkup(
    [["Скажи привіт", "Скільки час?"], ["Хто ти?", "Приховати клавіатуру"]],
    resize_keyboard=True
)

# Зберігаємо відомих користувачів (chat_id) та час запуску
known_users: set[int] = set()
start_time = datetime.now()


def is_admin(user_id: int) -> bool:
    return ADMIN_ID != 0 and user_id == ADMIN_ID


# /start — коротке привітання
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    known_users.add(update.effective_chat.id)
    await update.message.reply_text(
        "Привіт! Я бот з кнопками 🤖 Натисни /menu, щоб показати клавіатуру."
    )


# /menu — показати кнопки
async def menu_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    known_users.add(update.effective_chat.id)
    await update.message.reply_text(
        "Вибери опцію на клавіатурі 👇",
        reply_markup=MAIN_KB
    )


# /help — підказка
async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    known_users.add(update.effective_chat.id)
    await update.message.reply_text(
        "Команди:\n"
        "/start — привітання\n"
        "/menu — показати кнопки\n"
        "/help — підказка\n\n"
        "Або натискай кнопки знизу 🙂",
        reply_markup=MAIN_KB
    )


# === ДИСТАНЦІЙНЕ КЕРУВАННЯ (тільки для адміна) ===

# /status — стан бота та кількість користувачів
async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    uptime = datetime.now() - start_time
    hours, remainder = divmod(int(uptime.total_seconds()), 3600)
    minutes, seconds = divmod(remainder, 60)
    await update.message.reply_text(
        f"📊 *Статус бота*\n"
        f"⏱ Аптайм: {hours}г {minutes}хв {seconds}с\n"
        f"👥 Відомих користувачів: {len(known_users)}",
        parse_mode="Markdown"
    )


# /broadcast <текст> — розсилка повідомлення всім відомим користувачам
async def broadcast_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    if not context.args:
        await update.message.reply_text("Використання: /broadcast <текст>")
        return
    text = " ".join(context.args)
    sent = 0
    for chat_id in list(known_users):
        try:
            await context.bot.send_message(chat_id=chat_id, text=text)
            sent += 1
        except Exception:
            pass
    await update.message.reply_text(f"✅ Розіслано {sent} користувачам.")


# /users — показати список відомих chat_id
async def users_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    if not known_users:
        await update.message.reply_text("Поки немає відомих користувачів.")
        return
    ids = "\n".join(str(uid) for uid in sorted(known_users))
    await update.message.reply_text(f"👥 Відомі користувачі:\n{ids}")


# Обробка натискань (звичайні текстові повідомлення)
async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    known_users.add(update.effective_chat.id)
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
        await update.message.reply_text(text, reply_markup=MAIN_KB)


def main():
    app = Application.builder().token(TOKEN).build()

    # Звичайні команди
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu_cmd))
    app.add_handler(CommandHandler("help", help_cmd))

    # Команди дистанційного керування (тільки для адміна)
    app.add_handler(CommandHandler("status", status_cmd))
    app.add_handler(CommandHandler("broadcast", broadcast_cmd))
    app.add_handler(CommandHandler("users", users_cmd))

    # Будь-який текст (не команда) — у наш обробник кнопок
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_buttons))

    print("✅ Бот з кнопками запущений. У чаті натисни /menu.")
    app.run_polling()


if __name__ == "__main__":
    main()
