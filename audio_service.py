import os
from pydub import AudioSegment
import speech_recognition as sr
from gtts import gTTS
import noisereduce as nr
import numpy as np
from google import genai  # <--- NEW LIBRARY
import config

# --- 1. TEXT TO SPEECH ---
def text_to_speech(text, lang, output_path):
    try:
        tts_lang = lang
        if lang == 'uz': tts_lang = 'tr' 
        tts = gTTS(text=text, lang=tts_lang, slow=False)
        temp_mp3 = output_path + ".mp3"
        tts.save(temp_mp3)
        audio = AudioSegment.from_file(temp_mp3, format="mp3")
        audio.export(output_path, format="ogg", codec="libopus")
        if os.path.exists(temp_mp3): os.remove(temp_mp3)
        return True
    except Exception as e:
        print(f"TTS Error: {e}")
        return False

# --- 2. TRANSCRIPTION ---
def transcribe_audio(input_path, language_code):
    wav_path = input_path + ".wav"
    try:
        audio = AudioSegment.from_file(input_path, format="ogg")
        audio.export(wav_path, format="wav")
        r = sr.Recognizer()
        with sr.AudioFile(wav_path) as source:
            audio_data = r.record(source)
            text = r.recognize_google(audio_data, language=language_code)
        if os.path.exists(wav_path): os.remove(wav_path)
        return text
    except Exception:
        if os.path.exists(wav_path): os.remove(wav_path)
        return None

# --- 3. AUDIO EFFECTS (Robust) ---
def apply_effect(input_path, effect_name, output_path):
    try:
        audio = AudioSegment.from_file(input_path, format="ogg")

        if effect_name == "denoise":
            audio = audio.high_pass_filter(200)
            audio = audio.low_pass_filter(4000)
            audio = audio.set_channels(1).set_frame_rate(44100).set_sample_width(2)
            
            samples = np.array(audio.get_array_of_samples()).astype(np.float32)
            
            reduced_noise = nr.reduce_noise(y=samples, sr=44100, stationary=True, prop_decrease=0.65)
            
            audio = AudioSegment(
                data=reduced_noise.astype(np.int16).tobytes(),
                sample_width=2, frame_rate=44100, channels=1
            )
            audio = audio + 2

        elif effect_name == "chipmunk":
            new_rate = int(audio.frame_rate * 1.5)
            audio = audio._spawn(audio.raw_data, overrides={'frame_rate': new_rate})
            audio = audio.set_frame_rate(44100)

        elif effect_name == "monster":
            new_rate = int(audio.frame_rate * 0.6)
            audio = audio._spawn(audio.raw_data, overrides={'frame_rate': new_rate})
            audio = audio.set_frame_rate(44100)

        elif effect_name == "robot":
            delay_1 = AudioSegment.silent(duration=15) + audio
            audio = audio.overlay(delay_1)
            delay_2 = AudioSegment.silent(duration=30) + audio
            audio = audio.overlay(delay_2)

        elif effect_name == "reverse":
            audio = audio.reverse()

        audio.export(output_path, format="ogg", codec="libopus")
        return True
    except Exception as e:
        print(f"Audio Effect Error: {e}")
        return False

# --- 4. NEW AI SUMMARY (Robust Auto-Switching) ---
def get_ai_summary(text, target_lang_code):
    client = genai.Client(api_key=config.GEMINI_KEY)
    
    # We will try these models in order. 
    # If one fails (404 or 429), it jumps to the next one automatically.
     # Pro version (slower but powerful)
              # Pro version (slower but powerful)

    lang_name = "English"
    if "ru" in target_lang_code: lang_name = "Russian"
    if "uz" in target_lang_code: lang_name = "Uzbek"
    
    prompt = f"Summarize this text in 3 bullet points in {lang_name}: {text}"
    model_name = "gemini-2.5-flash" 

    try:
        print(f"🤖 Trying AI model: {model_name}...")
        response = client.models.generate_content(
            model=model_name, 
            contents=prompt
        )
        # If we get here, it worked!
        print(f"✅ Success with {model_name}!")
        return response.text
        
    except Exception as e:
        # Check for specific errors to print clean logs
        error_msg = str(e)
        if "429" in error_msg:
            print(f"⚠️ {model_name} is busy/quota exceeded.")
        elif "404" in error_msg:
            print(f"⚠️ {model_name} not found for your account.")
        else:
            print(f"❌ Error with {model_name}: {e}")

    return "Sorry, all AI models are currently busy. Please try again in a minute."