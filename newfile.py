import re
from io import BytesIO
import telebot
from telebot import types

BOT_TOKEN = "8345551411:AAF-CIu9IErrC6_mLmd-jeXjPY92UfMDX6U"

class NumberFormatterBot:
    def __init__(self, token: str):
        self.bot = telebot.TeleBot(token)
        self.MAX_MSG_CHARS = 3800
        self.register_handlers()

    def extract_numbers(self, text: str):
        return re.findall(r'\+?\d+', text)

    def normalize_numbers(self, numbers):
        out = []
        for n in numbers:
            n = n.strip()
            if not n:
                continue
            if n.startswith("01") and len(n) >= 10:
                n = "+880" + n[1:]
            elif not n.startswith("+"):
                n = "+" + n
            out.append(n)
        return out

    def split_or_file(self, chat_id, text: str, caption: str):
        if len(text) <= self.MAX_MSG_CHARS:
            self.bot.send_message(chat_id, caption + "\n\n" + text)
        else:
            bio = BytesIO(text.encode("utf-8"))
            bio.seek(0)
            self.bot.send_document(chat_id, ("numbers_with_plus.txt", bio), caption=caption)

    def register_handlers(self):
        @self.bot.message_handler(commands=['start', 'help'])
        def send_welcome(message):
            markup = types.InlineKeyboardMarkup()
            markup.add(types.InlineKeyboardButton("📥 Send Numbers", callback_data="send_numbers"))
            markup.add(types.InlineKeyboardButton("📄 Upload File", callback_data="upload_file"))

            msg = (
                "👋 Welcome!\n\n"
                "This bot will add a '+' prefix to your numbers.\n"
                "✔ Supports Bangladeshi numbers (01 → +880).\n"
                "✔ Works with both text and .txt files.\n\n"
                "Choose an option below : 📞 Contact Support @FoXyMx3"
            )
            self.bot.send_message(message.chat.id, msg, reply_markup=markup)

        @self.bot.callback_query_handler(func=lambda call: True)
        def handle_callback(call):
            if call.data == "send_numbers":
                self.bot.answer_callback_query(call.id, "Send numbers as text message.")
                self.bot.send_message(call.message.chat.id, "Please send numbers separated by spaces/commas/newlines.")
            elif call.data == "upload_file":
                self.bot.answer_callback_query(call.id, "Upload a .txt file with numbers.")
                self.bot.send_message(call.message.chat.id, "Please upload a .txt file containing numbers.")

        @self.bot.message_handler(content_types=['text'])
        def handle_text(message):
            numbers = self.extract_numbers(message.text or "")
            if not numbers:
                self.bot.reply_to(message, "❌ No numbers detected. Please send digits like 01712345678 or +8801712345678.")
                return
            normalized = self.normalize_numbers(numbers)
            result_text = "\n".join(normalized)
            self.split_or_file(message.chat.id, result_text, "✅ Here are your formatted numbers:")

        @self.bot.message_handler(content_types=['document'])
        def handle_document(message):
            doc = message.document
            file_info = self.bot.get_file(doc.file_id)
            downloaded = self.bot.download_file(file_info.file_path)
            try:
                text = downloaded.decode("utf-8")
            except:
                try:
                    text = downloaded.decode("latin-1")
                except:
                    self.bot.reply_to(message, "❌ Could not read file. Please upload a plain .txt file.")
                    return
            numbers = self.extract_numbers(text)
            if not numbers:
                self.bot.reply_to(message, "❌ No numbers found in file.")
                return
            normalized = self.normalize_numbers(numbers)
            result_text = "\n".join(normalized)
            self.split_or_file(message.chat.id, result_text, "✅ Processed numbers:")

    def run(self):
        print("Bot started...")
        self.bot.infinity_polling(timeout=60, long_polling_timeout=60)

if __name__ == "__main__":
    if not BOT_TOKEN or BOT_TOKEN == "YOUR_REAL_BOT_TOKEN_HERE":
        raise SystemExit("❌ Please set your BOT_TOKEN inside the script.")
    NumberFormatterBot(BOT_TOKEN).run()