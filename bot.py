import os
import asyncio
import time
import humanize
from pyrogram import filters

# --- ARIA2 HELPER ---
async def aria2_download(url, filename):
    """Downloads a file using multi-threaded Aria2c"""
    command = [
        "aria2c",
        "--num-connections=16",    # 16 connections per server (1DM style)
        "--split=16",             # Split file into 16 pieces
        "--min-split-size=1M",    # Minimum split size
        "--max-connection-per-server=16",
        "--seed-time=0",          # Don't seed if it's a torrent
        "-d", DOWNLOAD_PATH,      # Download directory
        "-o", filename,           # Output filename
        url
    ]
    
    process = await asyncio.create_subprocess_exec(
        *command,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )
    
    # Wait for aria2 to finish
    stdout, stderr = await process.communicate()
    return process.returncode == 0

# --- UPDATED COMMAND ---
@app.on_message(filters.command("fast_dl") & filters.user(OWNER_ID))
async def fast_download(client, message):
    if len(message.command) < 2:
        return await message.reply("❌ Usage: `/fast_dl URL`")
        
    url = message.text.split(None, 1)[1]
    filename = f"1DM_{message.from_user.id}_{int(time.time())}.zip" # Default extension or auto-detect
    status = await message.reply("⚡ **1DM Engine Started**\n🚀 Multi-threading active (16 segments)...")
    
    start_time = time.time()

    # 1. DOWNLOAD PHASE (Multi-threaded)
    success = await aria2_download(url, filename)
    file_path = os.path.join(DOWNLOAD_PATH, filename)

    if not success or not os.path.exists(file_path):
        return await status.edit("❌ Download Failed. Check the URL.")

    # 2. UPLOAD PHASE (With Progress Bar)
    await status.edit("⬆️ **Download Complete!**\nUploading to Telegram Cloud...")
    
    try:
        await client.send_document(
            chat_id=message.chat.id,
            document=file_path,
            caption=f"✅ **Fast Download Complete**\n🌐 URL: {url}",
            progress=progress_bar, # Using the progress_bar function from your snippet
            progress_args=(status, start_time)
        )
        await status.delete()
    except Exception as e:
        await status.edit(f"❌ Upload Error: {e}")
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)
