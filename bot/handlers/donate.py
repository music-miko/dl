# Copyright (c) 2026 tusar404
# Licensed under the MIT License.


import contextlib

from pyrogram import filters
from pyrogram.enums import ParseMode
from pyrogram.handlers import CallbackQueryHandler, MessageHandler, PreCheckoutQueryHandler
from pyrogram.types import CallbackQuery, LabeledPrice, LinkPreviewOptions, Message, PreCheckoutQuery

from .. import LOGGER
from ..core.client import app
from ..core.mongo import mongo
from ..locale import text as t
from ..utils.buttons import keyboards
from ..utils.helper import menus, user_lang
from ..utils.registries import donate_registry as registry


async def send_donation_invoice(client, chat_id: int, user_id: int, amount: int, lang: str) -> bool:
    title = t("donate_invoice_title", lang)
    try:
        await client.send_invoice(
            chat_id,
            title=title,
            description=t("donate_invoice_description", lang),
            payload=f"donate:{user_id}:{amount}",
            currency="XTR",
            prices=[LabeledPrice(title, amount)],
        )
    except Exception as e:
        LOGGER.warning("Couldn't send donation invoice (%s Stars) to %s: %s", amount, user_id, e)
        return False
    return True


async def send_donate_menu(client, message: Message, lang: str) -> None:
    user_id = message.from_user.id
    await menus.clear(client, message.chat.id, user_id)
    sent = await message.reply_text(
        t("donate_text", lang), reply_markup=keyboards.donate_keyboard(), parse_mode=ParseMode.HTML,
    )
    menus.register(client, message.chat.id, user_id, sent.id)


@registry.on(MessageHandler, filters.command("donate") & filters.private)
async def donate_cmd(client, message: Message):
    lang = await user_lang(message)
    user_id = message.from_user.id

    if len(message.command) > 1:
        arg = message.command[1]
        if not arg.isdigit() or not 1 <= int(arg) <= 10000:
            await message.reply_text(t("donate_invalid_amount_text", lang), parse_mode=ParseMode.HTML)
            return
        if not await send_donation_invoice(client, message.chat.id, user_id, int(arg), lang):
            await message.reply_text(t("donate_failed_text", lang))
        return

    await send_donate_menu(client, message, lang)


@registry.on(CallbackQueryHandler, filters.regex(r"^donate:\d+$"))
async def donate_cb(client, callback_query: CallbackQuery):
    lang = await mongo.get_lang(callback_query.from_user.id)
    message = callback_query.message
    if not message:
        await callback_query.answer(t("expired_text", lang), show_alert=True)
        return

    await callback_query.answer()
    amount = int(callback_query.data.split(":", 1)[1])
    menus.forget(client, message.chat.id, message.id)

    if await send_donation_invoice(client, message.chat.id, callback_query.from_user.id, amount, lang):
        with contextlib.suppress(Exception):
            await message.delete()
    else:
        await message.edit_text(t("donate_failed_text", lang))


@registry.on(PreCheckoutQueryHandler)
async def pre_checkout(client, query: PreCheckoutQuery):
    if query.currency == "XTR" and str(query.invoice_payload).startswith("donate:"):
        await query.answer(ok=True)
    else:
        await query.answer(ok=False, error_message="This payment can't be processed.")


@registry.on(MessageHandler, filters.successful_payment & filters.private)
async def payment_received(client, message: Message):
    payment = message.successful_payment
    if payment.currency != "XTR":
        return

    amount = int(payment.total_amount)
    lang = await user_lang(message)
    await mongo.record_donation(message.from_user.id, amount, payment.telegram_payment_charge_id)
    LOGGER.info("Donation received: %s Stars from user_id=%s", amount, message.from_user.id)
    await message.reply_text(t("donate_thanks_text", lang, amount=amount))


@registry.on(MessageHandler, filters.command("paysupport") & filters.private)
async def paysupport_cmd(client, message: Message):
    lang = await user_lang(message)
    await message.reply_text(
        t("paysupport_text", lang, support=keyboards.support_url),
        parse_mode=ParseMode.HTML,
        link_preview_options=LinkPreviewOptions(is_disabled=True),
    )


registry.attach(app)
