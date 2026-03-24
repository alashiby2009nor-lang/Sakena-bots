import telebot
import os

# بيانات البوت والمالك
TOKEN = '8763834323:AAGBmH3_6dCQr-ylxw4NuReTv8B9kS_G66g'
OWNER_ID = 8523485486
DB_FILE = "chats_ids.txt" # ملف لحفظ ايديات القنوات والمجموعات

bot = telebot.TeleBot(TOKEN)

# وظيفة لحفظ ID جديد في الملف إذا لم يكن موجوداً
def save_chat_id(chat_id):
    if not os.path.exists(DB_FILE):
        open(DB_FILE, "w").close()
    
    with edit_file := open(DB_FILE, "r+"):
        ids = edit_file.read().splitlines()
        if str(chat_id) not in ids:
            edit_file.write(f"{chat_id}\n")

# وظيفة لجلب كل الـ IDs المخزنة
def get_all_chats():
    if not os.path.exists(DB_FILE):
        return []
    with open(DB_FILE, "r") as f:
        return [line.strip() for line in f.readlines()]

print("البوت يعمل بنظام الحفظ التلقائي... أضفه لأي قناة وسيسجلها.")

# 1. اكتشاف الإضافة في القنوات أو المجموعات وتخزينها
@bot.my_chat_member_handler()
def handle_new_chat(message):
    new_status = message.new_chat_member.status
    if new_status in ['administrator', 'member']:
        chat_id = message.chat.id
        save_chat_id(chat_id)
        print(f"✅ تم إضافة قناة/مجموعة جديدة: {chat_id}")

# 2. استقبال الرسالة من المالك فقط ونشرها للجميع
@bot.message_handler(func=lambda message: message.from_user.id == OWNER_ID)
def broadcast_to_all(message):
    all_chats = get_all_chats()
    
    if not all_chats:
        bot.reply_to(message, "❌ لا توجد قنوات أو مجموعات مسجلة بعد.")
        return

    status_msg = bot.reply_to(message, f"⏳ جاري النشر في {len(all_chats)} وجهة...")
    
    success = 0
    fail = 0
    
    for chat_id in all_chats:
        try:
            bot.copy_message(chat_id=chat_id, from_chat_id=message.chat.id, message_id=message.message_id)
            success += 1
        except Exception:
            fail += 1
            
    bot.edit_message_text(
        chat_id=message.chat.id,
        message_id=status_msg.message_id,
        text=f"✅ اكتمل النشر:\n- نجاح: {success}\n- فشل: {fail} (ربما طردوا البوت)"
    )

bot.infinity_polling(allowed_updates=['message', 'my_chat_member'])
