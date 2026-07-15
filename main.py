import os
import time
import requests
import telebot
import google.generativeai as genai
from threading import Thread
from flask import Flask

# 1. सभी ज़रूरी Keys का सेटअप
BOT_TOKEN = "8703554051:AAE5qlPyhu2QVJarbzQisTNYSQPbnEJ3iM4"
CHAT_ID = "-1004418908300"
GEMINI_KEY = "AQ.Ab8RN6L2FZ06EWykf6JMSFToOqCa-txDiMCY6yrpQXMPzO0qhg"

# बोट और AI को चालू करना
bot = telebot.TeleBot(BOT_TOKEN)
genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel('gemini-pro')

# 2. रोज़ ऑटोमैटिक स्टडी क्वेश्चन भेजने का फंक्शन
def send_daily_question():
    while True:
        try:
            prompt = "Generate a tough and important Class 10 CBSE Board exam question (can be from Physics, Chemistry, or Maths). Provide the question first, then some space, and then the detailed solution/explanation in Hindi and English mix. Keep it highly engaging."
            response = model.generate_content(prompt)
            
            message_text = f"📚 **आज का चैलेंज (Class 10 Board Special):**\n\n{response.text}"
            bot.send_message(CHAT_ID, message_text, parse_mode="Markdown")
            
            # हर 24 घंटे (86400 सेकंड) में एक बार भेजने के लिए टिमर
            time.sleep(86400)
        except Exception as e:
            print(f"Error sending daily question: {e}")
            time.sleep(60)

# 3. जब ग्रुप में कोई बोट को टैग करके सवाल पूछे तो AI जवाब दे
@bot.message_handler(func=lambda message: True)
def reply_to_group(message):
    # बोट का यूजरनेम चेक करना
    if message.chat.id == int(CHAT_ID) and f"@{bot.get_me().username}" in message.text:
        try:
            user_query = message.text.replace(f"@{bot.get_me().username}", "").strip()
            if not user_query:
                bot.reply_to(message, "हाँ जी! क्लास 10th की पढ़ाई से जुड़ा कोई भी सवाल पूछिए, मैं मदद के लिए तैयार हूँ। 👍")
                return
                
            bot.send_chat_action(CHAT_ID, 'typing')
            
            # Gemini से जवाब लेना
            ai_prompt = f"You are an expert Class 10 CBSE teacher. Answer the student's question clearly in a friendly Hindi-English mixed language. Question: {user_query}"
            ai_response = model.generate_content(ai_prompt)
            
            bot.reply_to(message, ai_response.text, parse_mode="Markdown")
        except Exception as e:
            print(f"Error replying: {e}")

# 4. बोट को 24 घंटे ऑनलाइन रखने के लिए डमी वेब सर्वर (Flask)
app = Flask('')

@app.route('/')
def home():
    return "Bot is alive!"

def run_server():
    app.run(host='0.0.0.0', port=8080)

# सब कुछ एक साथ चालू करना
if __name__ == "__main__":
    # डेली क्वेश्चन वाले फंक्शन को अलग बैकग्राउंड में चलाना
    Thread(target=send_daily_question).start()
    # वेब सर्वर को अलग बैकग्राउंड में चलाना
    Thread(target=run_server).start()
    
    print("Bot is successfully running...")
    bot.infinity_polling()
  
