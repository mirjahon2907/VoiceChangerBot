# main.py
import os
import telebot
from telebot import types
import config
import audio_service

bot = telebot.TeleBot(config.API_TOKEN)

# --- UTILS ---
def safe_edit_text(chat_id, message_id, text, markup=None):
    try:
        bot.edit_message_text(text, chat_id, message_id, reply_markup=markup)
    except Exception as e:
        print(f"⚠️ UI Update Warning: {e}")

def get_main_menu(chat_id):
    t = lambda k: config.get_text(chat_id, k)
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    
    markup.add(
        types.KeyboardButton(t('menu_voice')),
        types.KeyboardButton(t('menu_tts')),
        types.KeyboardButton(t('menu_transcribe')),
        types.KeyboardButton(t('menu_summary')),
        types.KeyboardButton(t('menu_denoise')),
        types.KeyboardButton(t('menu_lang')),
    )
    markup.row(types.KeyboardButton(t('menu_start')))
    return markup

# --- 1. START ---
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    chat_id = message.chat.id
    # Default to Voice Changer Mode
    config.user_data[chat_id] = {'lang': 'en', 'mode': 'changer'} 
    
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("🇺🇿 O'zbekcha", callback_data="set_lang_uz"),
        types.InlineKeyboardButton("🇷🇺 Русский", callback_data="set_lang_ru"),
        types.InlineKeyboardButton("🇺🇸 English", callback_data="set_lang_en")
    )
    bot.send_message(chat_id, "Please choose your language / Iltimos tilni tanlang:", reply_markup=markup)
    
    menu = get_main_menu(chat_id)
    bot.send_message(chat_id, "👇 Menu:", reply_markup=menu)

# --- 2. VOICE HANDLER (SMART MODES) ---
@bot.message_handler(content_types=['voice'])
def handle_voice(message):
    chat_id = message.chat.id
    if chat_id not in config.user_data: config.user_data[chat_id] = {'lang': 'en', 'mode': 'changer'}
    t = lambda k: config.get_text(chat_id, k)
    
    current_mode = config.user_data[chat_id].get('mode', 'changer')
    
    # 🛑 Reject if in TTS mode
    if current_mode == 'tts':
        bot.reply_to(message, t('err_expect_text'))
        return

    try:
        file_info = bot.get_file(message.voice.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        filename = f"voice_{chat_id}.ogg"
        with open(filename, 'wb') as new_file:
            new_file.write(downloaded_file)
        
        config.user_data[chat_id]['file'] = filename

        # --- MODE 1: VOICE CHANGER (Show Effect Buttons) ---
        if current_mode == 'changer':
            markup = types.InlineKeyboardMarkup()
            markup.row_width = 2
            markup.add(
                types.InlineKeyboardButton(t('btn_chipmunk'), callback_data="chipmunk"),
                types.InlineKeyboardButton(t('btn_monster'), callback_data="monster"),
                types.InlineKeyboardButton(t('btn_robot'), callback_data="robot"),
                types.InlineKeyboardButton(t('btn_reverse'), callback_data="reverse")
            )
            bot.reply_to(message, t('choose_action'), reply_markup=markup)
            return

        # --- MODE 2: DENOISE (Auto-Execute) ---
        if current_mode == 'denoise':
            msg = bot.reply_to(message, f"{t('working')} ⏳")
            out_filename = f"processed_{chat_id}.ogg"
            
            if audio_service.apply_effect(filename, "denoise", out_filename):
                with open(out_filename, 'rb') as f:
                    bot.send_voice(chat_id, f, caption=f"{t('voice_caption')} 🧹")
                os.remove(out_filename)
                bot.delete_message(chat_id, msg.message_id)
            else:
                bot.edit_message_text(t('error'), chat_id, msg.message_id)
            return

        # --- MODE 3: TRANSCRIPTION (Show Lang Picker) ---
        if current_mode == 'transcribe':
            markup = types.InlineKeyboardMarkup()
            markup.row(
                types.InlineKeyboardButton("🇷🇺 RU", callback_data="do_transcribe_ru-RU"),
                types.InlineKeyboardButton("🇺🇿 UZ", callback_data="do_transcribe_uz-UZ"),
                types.InlineKeyboardButton("🇺🇸 EN", callback_data="do_transcribe_en-US")
            )
            bot.reply_to(message, t('transcribe_lang'), reply_markup=markup)
            return

        # --- MODE 4: AI SUMMARY (Show Lang Picker) ---
        if current_mode == 'summary':
            markup = types.InlineKeyboardMarkup()
            markup.row(
                types.InlineKeyboardButton("🇷🇺 RU", callback_data="do_summary_ru-RU"),
                types.InlineKeyboardButton("🇺🇿 UZ", callback_data="do_summary_uz-UZ"),
                types.InlineKeyboardButton("🇺🇸 EN", callback_data="do_summary_en-US")
            )
            bot.reply_to(message, t('transcribe_lang'), reply_markup=markup)
            return

    except Exception as e:
        bot.reply_to(message, f"Error: {e}")

# --- 3. TEXT HANDLER (SET MODES) ---
@bot.message_handler(content_types=['text'])
def handle_text(message):
    chat_id = message.chat.id
    text = message.text
    if chat_id not in config.user_data: config.user_data[chat_id] = {'lang': 'en', 'mode': 'changer'}
    t = lambda k: config.get_text(chat_id, k)

    # --- A. ALWAYS ACTIVE BUTTONS ---
    if text == t('menu_start'):
        send_welcome(message)
        return

    if text == t('menu_lang'):
        markup = types.InlineKeyboardMarkup()
        markup.add(
            types.InlineKeyboardButton("🇺🇿 O'zbekcha", callback_data="set_lang_uz"),
            types.InlineKeyboardButton("🇷🇺 Русский", callback_data="set_lang_ru"),
            types.InlineKeyboardButton("🇺🇸 English", callback_data="set_lang_en")
        )
        bot.reply_to(message, "Choose language:", reply_markup=markup)
        return

    # --- B. SET MODES ---
    
    if text == t('menu_voice'):
        config.user_data[chat_id]['mode'] = 'changer'
        bot.reply_to(message, t('mode_changer_active'))
        return

    if text == t('menu_tts'):
        config.user_data[chat_id]['mode'] = 'tts'
        bot.reply_to(message, t('mode_tts_active'))
        return

    if text == t('menu_denoise'):
        config.user_data[chat_id]['mode'] = 'denoise'
        bot.reply_to(message, t('mode_denoise_active'))
        return
        
    if text == t('menu_transcribe'):
        config.user_data[chat_id]['mode'] = 'transcribe'
        bot.reply_to(message, t('mode_transcribe_active'))
        return
        
    if text == t('menu_summary'):
        config.user_data[chat_id]['mode'] = 'summary'
        bot.reply_to(message, t('mode_summary_active'))
        return

    # --- C. INPUT HANDLING ---
    
    current_mode = config.user_data[chat_id].get('mode', 'changer')

    # If user sends text but is in a VOICE mode
    if current_mode != 'tts':
        bot.reply_to(message, t('err_expect_voice'))
        return

    # If in TTS mode, process text
    config.user_data[chat_id]['text_to_speak'] = text
    markup = types.InlineKeyboardMarkup()
    markup.row(
        types.InlineKeyboardButton("🇺🇸 English", callback_data="tts_lang_en"),
        types.InlineKeyboardButton("🇷🇺 Русский", callback_data="tts_lang_ru"),
        types.InlineKeyboardButton("🇺🇿 O'zbekcha", callback_data="tts_lang_uz")
    )
    bot.reply_to(message, t('ask_tts_lang'), reply_markup=markup)

# --- 4. CALLBACKS ---
@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    chat_id = call.message.chat.id
    data = call.data
    
    if chat_id not in config.user_data: config.user_data[chat_id] = {'lang': 'en'}
    t = lambda k: config.get_text(chat_id, k)

    # Language
    if data.startswith("set_lang_"):
        lang = data.split("_")[-1]
        config.user_data[chat_id]['lang'] = lang
        safe_edit_text(chat_id, call.message.message_id, config.get_text(chat_id, 'lang_set'))
        new_menu = get_main_menu(chat_id)
        bot.send_message(chat_id, "OK!", reply_markup=new_menu)
        return

    # TTS
    if data.startswith("tts_lang_"):
        chosen_lang = data.split("_")[-1]
        if 'text_to_speak' not in config.user_data[chat_id]:
            bot.answer_callback_query(call.id, "Expired.")
            return
        text = config.user_data[chat_id]['text_to_speak']
        safe_edit_text(chat_id, call.message.message_id, f"{t('working')} ⏳")
        out_filename = f"tts_{chat_id}.ogg"
        success = audio_service.text_to_speech(text, chosen_lang, out_filename)
        if success:
            with open(out_filename, 'rb') as f:
                bot.send_voice(chat_id, f, caption=t('tts_done'))
            os.remove(out_filename)
            bot.delete_message(chat_id, call.message.message_id)
        else:
            bot.send_message(chat_id, t('error'))
        return

    # File Check
    if 'file' not in config.user_data[chat_id]:
        bot.answer_callback_query(call.id, "File missing.")
        return
    src_file = config.user_data[chat_id]['file']

    # Transcribe Action
    if data.startswith("do_transcribe_"):
        code = data.split("_")[-1]
        safe_edit_text(chat_id, call.message.message_id, t('listening'))
        text = audio_service.transcribe_audio(src_file, code)
        if text:
            bot.send_message(chat_id, f"*{t('transcription_header')}:*\n\n{text}", parse_mode="Markdown")
        else:
            bot.send_message(chat_id, t('error'))
        bot.delete_message(chat_id, call.message.message_id)
        return

    # Summary Action
    if data.startswith("do_summary_"):
        code = data.split("_")[-1]
        safe_edit_text(chat_id, call.message.message_id, t('wait_summary'))
        text = audio_service.transcribe_audio(src_file, code)
        if not text:
            bot.send_message(chat_id, "Transcription failed.")
            return
        summary = audio_service.get_ai_summary(text, code)
        if summary:
            response = f"{t('summary_header')}\n{summary}\n\nOriginal: {text}"
            bot.send_message(chat_id, response)
        else:
            bot.send_message(chat_id, "AI Summary failed.")
        bot.delete_message(chat_id, call.message.message_id)
        return

    # Voice Effects
    bot.answer_callback_query(call.id, "Processing...")
    safe_edit_text(chat_id, call.message.message_id, f"{t('working')} ⏳")
    out_filename = f"processed_{chat_id}.ogg"
    success = audio_service.apply_effect(src_file, data, out_filename)
    if success:
        with open(out_filename, 'rb') as f:
            bot.send_voice(chat_id, f, caption=f"{t('voice_caption')} 🎙️")
        os.remove(out_filename)
        bot.delete_message(chat_id, call.message.message_id)
    else:
        bot.send_message(chat_id, t('error'))

# main.py (Bottom Section)

import time
from requests.exceptions import ReadTimeout, ConnectionError

if __name__ == '__main__':
    print("Bot is running... (Press Ctrl+C to stop)")
    while True:
        try:
            # timeout=90 keeps the connection open longer
            # long_polling_timeout=5 helps with unstable internet
            bot.infinity_polling(timeout=90, long_polling_timeout=5)
        except (ConnectionError, ReadTimeout) as e:
            print("⚠️ Network error. Reconnecting in 5 seconds...")
            time.sleep(5)
        except Exception as e:
            print(f"❌ Critical Error: {e}")
            print("Restarting in 5 seconds...")
            time.sleep(5)