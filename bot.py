import asyncio
from pyrogram import Client, filters
from pytgcalls import PyTgCalls
from pytgcalls.types.input_stream import InputStream, InputAudioStream
from pytgcalls.types.input_stream.quality import HighQualityAudio
import yt_dlp

API_ID = 30549295
API_HASH = "0e85861e350598aa268168166ce556e2"
BOT_TOKEN = "8220152672:AAHQx80h_nPpCANpDa2LzDXEHaUogzs1m4c"
ADMIN_ID = 8409052846  # your telegram id

app = Client("music_bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)
vc = PyTgCalls(app)

queue = {}
users = set()

def download_audio(url):
    ydl_opts = {
        'format': 'bestaudio',
        'outtmpl': 'song.%(ext)s',
        'quiet': True
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        return ydl.prepare_filename(info)

@app.on_message(filters.private)
async def save_user(client, message):
    users.add(message.from_user.id)

# 📢 Broadcast
@app.on_message(filters.command("broadcast"))
async def broadcast(client, message):
    if message.from_user.id != ADMIN_ID:
        return
    text = message.text.split(None, 1)[1]
    for user in users:
        try:
            await app.send_message(user, text)
        except:
            pass
    await message.reply("Broadcast sent!")

# ▶️ Play
@app.on_message(filters.command("play"))
async def play(_, message):
    query = message.text.split(None, 1)[1]

    msg = await message.reply("🔍 Searching...")
    with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
        info = ydl.extract_info(f"ytsearch:{query}", download=False)['entries'][0]
        url = info['webpage_url']

    file = download_audio(url)

    chat_id = message.chat.id
    await vc.join_group_call(
        chat_id,
        InputStream(
            InputAudioStream(file),
            HighQualityAudio()
        )
    )

    await msg.edit(f"▶️ Playing: {info['title']}")

# ⏸ Pause
@app.on_message(filters.command("pause"))
async def pause(_, message):
    await vc.pause_stream(message.chat.id)
    await message.reply("⏸ Paused")

# ▶ Resume
@app.on_message(filters.command("resume"))
async def resume(_, message):
    await vc.resume_stream(message.chat.id)
    await message.reply("▶ Resumed")

# ⏹ Stop
@app.on_message(filters.command("stop"))
async def stop(_, message):
    await vc.leave_group_call(message.chat.id)
    await message.reply("⏹ Stopped")

# ⏭ Skip (basic)
@app.on_message(filters.command("skip"))
async def skip(_, message):
    await vc.leave_group_call(message.chat.id)
    await message.reply("⏭ Skipped (replay new song)")

# ⏩ Fast forward (20 sec)
@app.on_message(filters.command("fast"))
async def fast(_, message):
    await message.reply("⏩ Fast forward not fully supported in stream (needs advanced seek)")

# 🎥 Video (basic)
@app.on_message(filters.command("video"))
async def video(_, message):
    await message.reply("🎥 Video streaming requires extra setup (FFmpeg + video stream)")

app.start()
vc.start()
print("Bot Started!")
idle = asyncio.get_event_loop().run_forever()
