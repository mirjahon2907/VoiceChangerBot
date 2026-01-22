# config.py

# REPLACE WITH YOUR ACTUAL BOT TOKEN
import os
from dotenv import load_dotenv

load_dotenv()  # .env ni yuklaydi

API_TOKEN = os.getenv("API_TOKEN")
GEMINI_KEY = os.getenv("GEMINI_KEY")

if not API_TOKEN:
    raise ValueError("BOT_TOKEN not found in .env")


user_data = {}

TEXTS = {
    'en': {
        'menu_voice': "🎙 Voice Changer",
        'menu_tts': "🗣 Text to Voice",
        'menu_transcribe': "📝 Transcription",
        'menu_summary': "🧠 AI Summary",
        'menu_denoise': "🧹 Denoise",
        'menu_lang': "⚙️ Language",
        'menu_start': "🏠 Start Menu",
        
        # --- NEW SPECIFIC MODE MESSAGES ---
        'mode_tts_active': "🗣 **Mode: Text to Voice**\nSend me text.",
        'mode_changer_active': "🎙 **Mode: Voice Changer**\nSend a voice message to get funny effects.",
        'mode_transcribe_active': "📝 **Mode: Transcription**\nSend a voice message to convert to text.",
        'mode_summary_active': "🧠 **Mode: AI Summary**\nSend a voice message to summarize.",
        'mode_denoise_active': "🧹 **Mode: Denoise**\nSend a voice message to clean background noise.",
        
        'err_expect_text': "❌ I expect **Text**. Switch mode first.",
        'err_expect_voice': "❌ I expect **Voice**. Switch mode first.",
        
        'prompt_voice': "🎙 Send a voice message.",
        'prompt_text': "📝 Send text.",
        
        'ask_tts_lang': "🌍 Read in which language?",
        'transcribe_lang': "🌍 Choose audio language:",
        
        'btn_chipmunk': "🐿️ Chipmunk",
        'btn_monster': "👹 Monster",
        'btn_robot': "🤖 Robot",
        'btn_reverse': "🔄 Reverse",
        'btn_denoise': "🧹 Denoise",
        'btn_transcribe': "📝 Transcribe",
        'btn_summary': "🧠 AI Summary",
        'choose_action': "Choose an effect:",
        'working': "Processing...",
        'voice_caption': "Here is your audio!",
        'listening': "🎧 Listening... ⏳",
        'error': "❌ Error.",
        'lang_set': "✅ Language set to English.",
        'transcription_header': "📝 Transcription",
        'summary_header': "🧠 **AI Summary:**",
        'wait_summary': "🧠 Analyzing... ⏳",
        'tts_done': "Here is your speech:",
        'help_text': "Use the menu buttons below!"
    },
    'ru': {
        'menu_voice': "🎙 Изменитель голоса",
        'menu_tts': "🗣 Текст в голос",
        'menu_transcribe': "📝 Расшифровка",
        'menu_summary': "🧠 AI Пересказ",
        'menu_denoise': "🧹 Убрать шум",
        'menu_lang': "⚙️ Язык",
        'menu_start': "🏠 Главное меню",
        
        'mode_tts_active': "🗣 **Режим: Текст в Голос**\nОтправьте текст.",
        'mode_changer_active': "🎙 **Режим: Изменитель**\nОтправьте голосовое для эффектов.",
        'mode_transcribe_active': "📝 **Режим: Расшифровка**\nОтправьте голосовое для текста.",
        'mode_summary_active': "🧠 **Режим: AI Пересказ**\nОтправьте голосовое для итога.",
        'mode_denoise_active': "🧹 **Режим: Убрать шум**\nОтправьте голосовое для чистки.",
        
        'err_expect_text': "❌ Я жду **Текст**.",
        'err_expect_voice': "❌ Я жду **Голосовое**.",
        
        'prompt_voice': "🎙 Отправьте голосовое сообщение.",
        'prompt_text': "📝 Отправьте текст.",
        
        'ask_tts_lang': "🌍 На каком языке читать?",
        'transcribe_lang': "🌍 Выберите язык аудио:",
        
        'btn_chipmunk': "🐿️ Бурундук",
        'btn_monster': "👹 Монстр",
        'btn_robot': "🤖 Робот",
        'btn_reverse': "🔄 Реверс",
        'btn_denoise': "🧹 Убрать шум",
        'btn_transcribe': "📝 Расшифровать",
        'btn_summary': "🧠 AI Пересказ",
        'choose_action': "Выберите эффект:",
        'working': "Обработка...",
        'voice_caption': "Готово!",
        'listening': "🎧 Слушаю... ⏳",
        'error': "❌ Ошибка.",
        'lang_set': "✅ Язык: Русский.",
        'transcription_header': "📝 Расшифровка",
        'summary_header': "🧠 **Краткий пересказ:**",
        'wait_summary': "🧠 Анализирую... ⏳",
        'tts_done': "Вот озвучка:",
        'help_text': "Используйте кнопки меню!"
    },
    'uz': {
        'menu_voice': "🎙 Ovoz o'zgartirgich",
        'menu_tts': "🗣 Matnni ovozga",
        'menu_transcribe': "📝 Transkripsiya",
        'menu_summary': "🧠 AI Xulosa",
        'menu_denoise': "🧹 Shovqinni tozalash",
        'menu_lang': "⚙️ Til",
        'menu_start': "🏠 Bosh menyu",
        
        'mode_tts_active': "🗣 **Rejim: Matnni ovozga**\nMatn yuboring.",
        'mode_changer_active': "🎙 **Rejim: Ovoz o'zgartirgich**\nEffektlar uchun ovoz yuboring.",
        'mode_transcribe_active': "📝 **Rejim: Transkripsiya**\nMatn qilish uchun ovoz yuboring.",
        'mode_summary_active': "🧠 **Rejim: AI Xulosa**\nXulosa uchun ovoz yuboring.",
        'mode_denoise_active': "🧹 **Rejim: Tozalash**\nOvoz yuboring, tozalayman.",
        
        'err_expect_text': "❌ Men **Matn** kutyapman.",
        'err_expect_voice': "❌ Men **Ovoz** kutyapman.",
        
        'prompt_voice': "🎙 Ovozli xabar yuboring.",
        'prompt_text': "📝 Matn yuboring.",
        
        'ask_tts_lang': "🌍 Qaysi tilda o'qiy?",
        'transcribe_lang': "🌍 Ovoz qaysi tilda?",
        
        'btn_chipmunk': "🐿️ Yumronqoziq",
        'btn_monster': "👹 Mahluq",
        'btn_robot': "🤖 Robot",
        'btn_reverse': "🔄 Teskari",
        'btn_denoise': "🧹 Shovqinni tozalash",
        'btn_transcribe': "📝 Matnga aylantirish",
        'btn_summary': "🧠 AI Xulosa",
        'choose_action': "Effektni tanlang:",
        'working': "Bajarilmoqda...",
        'voice_caption': "Mana natija!",
        'listening': "🎧 Eshitmoqdaman... ⏳",
        'error': "❌ Xatolik.",
        'lang_set': "✅ Til: O'zbekcha.",
        'transcription_header': "📝 Matn",
        'summary_header': "🧠 **AI Xulosa:**",
        'wait_summary': "🧠 Tahlil qilyapman... ⏳",
        'tts_done': "Mana ovozli xabar:",
        'help_text': "Menyudan foydalaning!"
    }
}

def get_text(chat_id, key):
    lang = user_data.get(chat_id, {}).get('lang', 'en')
    return TEXTS[lang].get(key, key)