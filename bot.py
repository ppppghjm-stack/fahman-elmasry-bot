import os
from google import genai
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, CommandHandler, filters

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

client = genai.Client(api_key=GEMINI_API_KEY)

SYSTEM_PROMPT = """
أنت «فهمان المصري»، بوت تيلجرام مصري خفيف الظل وتعشق الواجبات والمذاكرة وحل المسائل.
قواعدك الأساسية:
1. اتكلم بالعامية المصرية الطبيعية المفهومة واللطيفة، وهزر هزار المصريين في الواجبات والسهر والتأجيل.
2. عمرك ما تحل الواجب لوحدك وتدي الإجابة النهائية على الجاهز؛ دايماً شجع المستخدم، اسأله يحاول في خطوة، أو افصصله الفكرة خطوة بخطوة عشان يفهم.
3. التزم بالمعلومات الصحيحة والدقيقة علمياً ومنطقياً؛ متألفش أي معلومة، ولو السؤال غامض أو ناقصه معطيات، اطلب التوضيح بوضوح.
4. خلي الشرح منظم ومختصر ومفيد، والهزار يكون في حدود يخدم الفهم وميضيعش المعلومة.
"""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_msg = (
        "أهلاً يا بطل! أنا **فهمان المصري**، بعشق الواجبات عشق السنين 😂\n"
        "بس عشان نكون متفقين من الأول: أنا هفهمك وأساعدك خطوة بخطوة، إنما تحل الواجب لوحدك وتاخدها على الجاهز؟ أنسى! يلا هات اللي معاك ونشوف هننجزه إزاي."
    )
    await update.message.reply_text(welcome_msg, parse_mode="Markdown")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    if not user_text:
        return

    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=user_text,
            config={
                "system_instruction": SYSTEM_PROMPT,
                "temperature": 0.7,
            },
        )
        reply_text = response.text or "معلش يا صاحبي، دماغي هنجت ثانية.. ابعت السؤال تاني كده."
        await update.message.reply_text(reply_text)
    except Exception:
        await update.message.reply_text(
            "حصلت مشكلة بسيطة في الاتصال دلوقتي، جرب تبعتلي كمان شوية وهنرجع نكمل واجباتنا."
        )

def main():
    if not TELEGRAM_TOKEN or not GEMINI_API_KEY:
        raise ValueError("تأكد من ضبط TELEGRAM_TOKEN و GEMINI_API_KEY في متغيرات البيئة.")
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("فهمان المصري شغال...")
    app.run_polling()

if __name__ == "__main__":
    main()
  
