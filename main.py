import os
import math
import shutil

from pyrogram import Client, filters

from config import API_ID, API_HASH, BOT_TOKEN, DEFAULT_SPLIT_MB

app = Client(
    "SplitBot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

# User-wise split size
user_sizes = {}


@app.on_message(filters.command("start"))
async def start(_, message):
    await message.reply_text(
        "👋 Welcome!\n\n"
        "Commands:\n"
        "/split 100  -> Set split size to 100MB\n\n"
        "Then send any file."
    )


@app.on_message(filters.command("split"))
async def split_cmd(_, message):
    try:
        size = int(message.command[1])

        if size < 1:
            return await message.reply("Minimum 1MB.")

        user_sizes[message.from_user.id] = size

        await message.reply(
            f"✅ Split size set to {size} MB."
        )

    except:
        await message.reply(
            "Usage:\n/split 100"
        )


@app.on_message(filters.document | filters.video | filters.audio)
async def split_file_handler(_, message):

    status = await message.reply("⬇ Downloading...")

    file_path = await message.download()

    split_mb = user_sizes.get(
        message.from_user.id,
        DEFAULT_SPLIT_MB
    )

    chunk_size = split_mb * 1024 * 1024

    output_dir = file_path + "_parts"

    os.makedirs(output_dir, exist_ok=True)

    await status.edit("✂ Splitting...")

    file_size = os.path.getsize(file_path)

    total = math.ceil(file_size / chunk_size)

    with open(file_path, "rb") as f:

        for i in range(total):

            data = f.read(chunk_size)

            if not data:
                break

            name = os.path.basename(file_path)

            out = os.path.join(
                output_dir,
                f"{name}.part{i+1}"
            )

            with open(out, "wb") as o:
                o.write(data)

    await status.edit("📤 Uploading...")

    files = sorted(os.listdir(output_dir))

    for file in files:

        await message.reply_document(
            os.path.join(output_dir, file)
        )

    shutil.rmtree(output_dir)
    os.remove(file_path)

    await status.edit("✅ Done.")


app.run()