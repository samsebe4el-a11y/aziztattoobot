import os
import logging
from flask import Flask
from threading import Thread
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton, Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ConversationHandler, filters, ContextTypes

# --- KEEP ALIVE ---
app = Flask('')
@app.route('/')
def home(): return "Aziz Tattoo Bot 💜🖤 is alive!"
def run(): app.run(host='0.0.0.0', port=8080)
def keep_alive(): Thread(target=run).start()

# --- LOGGING ---
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

ADMIN_ID = int(os.getenv("ADMIN_ID"))
TOKEN = os.getenv("TELEGRAM_TOKEN")

LANG, NAME, PHONE, ZONE, SIZE, IDEA, PHOTO, DATE, COMMENT, CONFIRM = range(10)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    banner = ("💜 Aziz Tattoo Tashkent 🖤\n────────────────────────────\n"
              "🎨 Художественная татуировка в Ташкенте\n🖋 Запишитесь онлайн прямо сейчас\n"
              "────────────────────────────")
    keyboard = [[InlineKeyboardButton("🇷🇺 Русский", callback_data='ru'),
                 InlineKeyboardButton("🇺🇿 O‘zbekcha", callback_data='uz')]]
    await update.message.reply_text(banner, reply_markup=InlineKeyboardMarkup(keyboard))
    return LANG

async def choose_lang(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    lang = q.data; context.user_data["lang"] = lang
    await q.edit_message_text("Введите ваше имя:" if lang=="ru" else "Ismingizni kiriting:")
    return NAME

async def name_step(u, c): 
    c.user_data["name"]=u.message.text.strip(); l=c.user_data["lang"]
    await u.message.reply_text("Введите номер телефона (например: +99890 123 45 67):" if l=="ru"
                               else "Telefon raqamingizni kiriting (masalan: +99890 123 45 67):")
    return PHONE

async def phone_step(u, c):
    p=u.message.text.strip()
    if not p.startswith("+") or len(p)<9:
        await u.message.reply_text("⚠️ Введите корректный номер, например +99890 123 45 67"); return PHONE
    c.user_data["phone"]=p; l=c.user_data["lang"]
    await u.message.reply_text("Где хотите сделать тату? (например: предплечье, спина)" if l=="ru"
                               else "Tatuni qayerda xohlaysiz? (masalan: bilak, orqa)")
    return ZONE

async def zone_step(u,c):
    c.user_data["zone"]=u.message.text.strip(); l=c.user_data["lang"]
    await u.message.reply_text("Укажите примерный размер (10x15 см):" if l=="ru"
                               else "Taxminiy o‘lchamini kiriting (10x15 sm):")
    return SIZE

async def size_step(u,c):
    c.user_data["size"]=u.message.text.strip(); l=c.user_data["lang"]
    await u.message.reply_text("Опишите идею (например: волк в реалистичном стиле):" if l=="ru"
                               else "Tatuning g‘oyasini yozing (masalan: haqiqiy uslubdagi bo‘ri):")
    return IDEA

async def idea_step(u,c):
    c.user_data["idea"]=u.message.text.strip(); l=c.user_data["lang"]
    kb=[[KeyboardButton("Пропустить")]] if l=="ru" else [[KeyboardButton("O‘tkazib yuborish")]]
    await u.message.reply_text("Прикрепите фото-эскиз (или нажмите 'Пропустить'):" if l=="ru"
                               else "Rasm eskizni yuboring (yoki 'O‘tkazib yuborish' ni bosing):",
                               reply_markup=ReplyKeyboardMarkup(kb,resize_keyboard=True))
    return PHOTO

async def photo_step(u,c):
    c.user_data["photo"]=u.message.photo[-1].file_id if u.message.photo else None
    l=c.user_data["lang"]
    await u.message.reply_text("Выберите дату и время (10:00–20:00):" if l=="ru" else "Sana va vaqtni tanlang (10:00–20:00):")
    return DATE

async def date_step(u,c):
    c.user_data["date"]=u.message.text.strip(); l=c.user_data["lang"]
    await u.message.reply_text("Дополнительные пожелания (опционально):" if l=="ru" else "Qo‘shimcha izoh (ixtiyoriy):")
    return COMMENT

async def comment_step(u,c):
    c.user_data["comment"]=u.message.text.strip(); l=c.user_data["lang"]; d=c.user_data
    s=(f"💜 Aziz Tattoo Tashkent 🖤\n────────────────────────────\n"
       f"👤 Имя: {d['name']}\n📞 Телефон: {d['phone']}\n📍 Зона: {d['zone']}\n"
       f"📏 Размер: {d['size']}\n💡 Идея: {d['idea']}\n🗓 Дата: {d['date']}\n💬 Комментарий: {d['comment']}\n"
       "────────────────────────────\n✅ Отправить заявку?")
    kb=[[InlineKeyboardButton("✅ Да",callback_data='yes'),
         InlineKeyboardButton("🔄 Исправить",callback_data='no')]]
    await u.message.reply_text(s,reply_markup=InlineKeyboardMarkup(kb)); return CONFIRM

async def confirm_step(u,c):
    q=u.callback_query; await q.answer(); ch=q.data; d=c.user_data
    if ch=="yes":
        msg=(f"📩 Новая заявка Aziz Tattoo Tashkent!\n👤 Имя: {d['name']}\n📞 Телефон: {d['phone']}\n"
             f"📍 Зона: {d['zone']}\n📏 Размер: {d['size']}\n💡 Идея: {d['idea']}\n🗓 Дата: {d['date']}\n💬 Комментарий: {d['comment']}")
        await c.bot.send_message(chat_id=ADMIN_ID,text=msg)
        if d.get("photo"): await c.bot.send_photo(chat_id=ADMIN_ID,photo=d["photo"])
        await q.edit_message_text("🎯 Спасибо! Ваша заявка отправлена.\nМастер свяжется с вами для уточнения деталей.")
        c.user_data.clear(); return ConversationHandler.END
    else:
        await q.edit_message_text("🔁 Введите имя заново:"); return NAME

async def cancel(u,c):
    await u.message.reply_text("❌ Заявка отменена."); return ConversationHandler.END

def main():
    keep_alive()
    app=ApplicationBuilder().token(TOKEN).build()
    conv=ConversationHandler(
        entry_points=[CommandHandler("start",start)],
        states={
            LANG:[CallbackQueryHandler(choose_lang)],
            NAME:[MessageHandler(filters.TEXT & ~filters.COMMAND,name_step)],
            PHONE:[MessageHandler(filters.TEXT & ~filters.COMMAND,phone_step)],
            ZONE:[MessageHandler(filters.TEXT & ~filters.COMMAND,zone_step)],
            SIZE:[MessageHandler(filters.TEXT & ~filters.COMMAND,size_step)],
            IDEA:[MessageHandler(filters.TEXT & ~filters.COMMAND,idea_step)],
            PHOTO:[MessageHandler(filters.ALL,photo_step)],
            DATE:[MessageHandler(filters.TEXT & ~filters.COMMAND,date_step)],
            COMMENT:[MessageHandler(filters.TEXT & ~filters.COMMAND,comment_step)],
            CONFIRM:[CallbackQueryHandler(confirm_step)],
        },
        fallbacks=[CommandHandler("cancel",cancel)],
    )
    app.add_handler(conv); app.run_polling()

if __name__=="__main__": main()
