# Copyright (c) 2026 tusar404
# Licensed under the MIT License.


from pyrogram import filters
from pyrogram.handlers import MessageHandler
from pyrogram.types import Message

from ..locale import text as t
from ..utils.buttons import keyboards
from ..utils.helper import user_lang
from ..utils.registries import redirect_registry as registry


@registry.on(MessageHandler, filters.command(["donate", "mybot"]) & filters.private)
async def to_main_bot(client, message: Message):
    lang = await user_lang(message, touch=True)
    command = message.command[0].lower()
    await message.reply_text(
        t(f"redirect_{command}_text", lang),
        reply_markup=keyboards.open_main_bot_keyboard(command, lang),
    )
