# Copyright (c) 2026 tusar404
# Licensed under the MIT License.


import html

from pyrogram import filters
from pyrogram.enums import ParseMode
from pyrogram.handlers import MessageHandler
from pyrogram.types import LinkPreviewOptions, Message

from ..core.client import app
from ..core.config import config
from ..locale import text as t
from ..utils.buttons import build_clone_keyboard, keyboards
from ..utils.helper import user_lang
from ..utils.registries import start_registry as registry
from .clones import send_clone_list
from .donate import send_donate_menu


@registry.on(MessageHandler, filters.command("start") & filters.private)
async def start_cmd(client, message: Message):
    lang = await user_lang(message, touch=True)
    user = message.from_user
    is_main = client.me.id == config.bot_id

    if is_main and user and len(message.command) > 1:
        param = message.command[1].lower()
        if param == "donate":
            await send_donate_menu(client, message, lang)
            return
        if param == "mybot":
            await send_clone_list(message, lang)
            return

    body = t(
        "start_text", lang,
        user=html.escape((user.first_name if user else "") or "there"),
        bot_name=html.escape(client.me.first_name or ""),
        bot_username=client.me.username or "",
        updates=keyboards.updates_channel_username,
    )
    await message.reply_text(
        body,
        reply_markup=keyboards.start_keyboard(client.me.username or "", lang, is_main=is_main),
        parse_mode=ParseMode.HTML,
    )

    if is_main and user:
        await message.reply_text("🤖", reply_markup=build_clone_keyboard(user, lang))


@registry.on(MessageHandler, filters.command("privacy") & filters.private)
async def privacy_cmd(client, message: Message):
    lang = await user_lang(message)
    await message.reply_text(
        t("privacy_text", lang, support=keyboards.support_url),
        parse_mode=ParseMode.HTML,
        link_preview_options=LinkPreviewOptions(is_disabled=True),
    )


registry.attach(app)
