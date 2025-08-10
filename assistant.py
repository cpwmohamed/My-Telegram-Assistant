from telegram import Update
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext
from decouple import config
import pywhatkit
import pyttsx3

# تهيئة محرك تحويل النص إلى كلام (لن يعمل في بيئة الخادم لكن الكود يحتاجه)
try:
    engine = pyttsx3.init()
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[0].id)
    engine.setProperty('rate', 150)
    engine.setProperty('volume', 1.0)
except Exception as e:
    print(f"Warning: pyttsx3 engine could not be initialized. {e}")

# جلب التوكن من ملف .env
TOKEN = config('TOKEN')

def speak(text):
    """
    هذه الدالة تستخدم للرد الصوتي، لكنها لن تعمل على الخادم.
    لذلك، سنرسل الرد في رسالة نصية.
    """
    print("المساعد: " + text)
    return text

def start_command(update: Update, context: CallbackContext) -> None:
    """يرد على أمر /start"""
    response = speak("أهلاً بك! أنا مساعدك الشخصي. يمكنك استخدام الأوامر التالية:\n/بحث [استفسارك] - للبحث على جوجل\n/واتساب [رقم هاتف] [رسالة] - لإرسال رسالة واتساب\n")
    update.message.reply_text(response)

def search_command(update: Update, context: CallbackContext) -> None:
    """يبحث على جوجل ويرد على أمر /بحث"""
    query = " ".join(context.args)
    if not query:
        response = speak("الرجاء كتابة ما تريد البحث عنه بعد الأمر /بحث.")
        update.message.reply_text(response)
        return

    response = speak(f"جاري البحث عن {query}...")
    update.message.reply_text(response)

    try:
        pywhatkit.search(query)
        response = speak("لقد عرضت نتائج البحث في متصفح الإنترنت.")
        update.message.reply_text(response)
    except Exception as e:
        response = speak(f"عذرًا، حدث خطأ أثناء البحث: {e}")
        update.message.reply_text(response)

def whatsapp_command(update: Update, context: CallbackContext) -> None:
    """يرسل رسالة واتساب ويرد على أمر /واتساب"""
    try:
        phone_number = context.args[0]
        message = " ".join(context.args[1:])

        response = speak("جاري إرسال الرسالة...")
        update.message.reply_text(response)

        pywhatkit.sendwhatmsg_instantly(phone_number, message)
        response = speak("تم إرسال الرسالة بنجاح.")
        update.message.reply_text(response)
    except IndexError:
        response = speak("الرجاء استخدام الأمر بالشكل الصحيح: /واتساب [رقم هاتف] [رسالة]")
        update.message.reply_text(response)
    except Exception as e:
        response = speak(f"عذرًا، حدث خطأ أثناء إرسال الرسالة: {e}")
        update.message.reply_text(response)

def main() -> None:
    """تشغيل البوت."""
    updater = Updater(TOKEN, use_context=True)
    dispatcher = updater.dispatcher

    dispatcher.add_handler(CommandHandler("start", start_command))
    dispatcher.add_handler(CommandHandler("بحث", search_command))
    dispatcher.add_handler(CommandHandler("واتساب", whatsapp_command))

    updater.start_polling()
    updater.idle()

if __name__ == '__main__':
    main()