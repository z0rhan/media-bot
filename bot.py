import os
import re
import telebot
from yt_dlp import YoutubeDL
import time
import random

BOT_TOKEN = os.environ.get('BOT_TOKEN')
bot = telebot.TeleBot(BOT_TOKEN)

# Only these three are required for me
URL_PATTERNS = {
    "youtube": r"(https?://)?(www\.)?(youtube\.com|youtu\.be)/",
    "tiktok": r"(https?://)?(www\.)?tiktok\.com/",
    "instagram": r"(https?://)?(www\.)?instagram\.com/(reel|p|tv)/",
    "facebook": r"(https?://)?(www\.)?(facebook\.com/(reel/|share/)|fb\.watch/)"
}

# List of common User-Agent strings to rotate
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko)"
    " Chrome/115.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_4_1) AppleWebKit/605.1.15 (KHTML, like Gecko)"
    " Version/16.5 Safari/605.1.15",
    "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:116.0) Gecko/20100101 Firefox/116.0",
    "Mozilla/5.0 (Linux; Android 12; Pixel 5) AppleWebKit/537.36 (KHTML, like Gecko)"
    " Chrome/114.0.0.0 Mobile Safari/537.36",
]


# Detect platform
def get_platform(url):
    for platform, pattern in URL_PATTERNS.items():
        if re.search(pattern, url):
            return platform
    return None


# Download video with yt-dlp
def download_video(url, filename='video.mp4', max_size_mb=49):
    user_agent = random.choice(USER_AGENTS)

    ydl_opts = {
        'format': 'worst',
        'outtmpl': filename,
        'quiet': True,
        'merge_output_format': 'mp4',
        'filesize_max': max_size_mb * 1024 * 1024,
        'http_headers': {
            'User-Agent': user_agent
        }
    }
    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    return filename


# Add delays between requests
def delay(min_sec=2, max_sec=5):
    time.sleep(random.uniform(min_sec, max_sec))


# Command Handler
@bot.message_handler(commands=['howdy', 'hello'])
def send_greetings(message):
    bot.reply_to(message, "Howdy, guys and gals.")


# Handle regular messages
@bot.message_handler(content_types=['text'])
def handle_links(message):
    text = message.text
    if not text or text.startswith('/'):
        return

    urls = re.findall(r'(https?://[^\s]+)', text)
    if not urls:
        return

    for url in urls:
        platform = get_platform(url)
        if platform:
            file_path = None
            try:
                delay(3, 7)
                file_path = download_video(url)
                delay(2, 5)

                # Check file size before sending
                file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
                if file_size_mb > 49:
                    bot.reply_to(message, f"⚠️ File is too large to send ({file_size_mb:.2f} MB). Skipping.")
                    return

                with open(file_path, 'rb') as video:
                    bot.send_video(message.chat.id, video)

            except Exception as e:
                bot.reply_to(message, f"❌ Failed to download video: {e}")

            finally:
                if file_path and os.path.exists(file_path):
                    os.remove(file_path)
            return

# Start bot
try:
    bot.infinity_polling()
except Exception as e:
    print(f"Polling error: {e}")
