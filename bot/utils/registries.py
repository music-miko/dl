# Copyright (c) 2026 tusar404
# Licensed under the MIT License.


from .helper import HandlerRegistry

start_registry = HandlerRegistry("bot.handlers.start")
search_registry = HandlerRegistry("bot.handlers.search")
callback_registry = HandlerRegistry("bot.handlers.callback")
inline_registry = HandlerRegistry("bot.handlers.inline")
admin_registry = HandlerRegistry("bot.handlers.admin")
clones_registry = HandlerRegistry("bot.handlers.clones")
lang_registry = HandlerRegistry("bot.handlers.lang")
commands_registry = HandlerRegistry("bot.handlers.commands")
donate_registry = HandlerRegistry("bot.handlers.donate")
redirect_registry = HandlerRegistry("bot.handlers.redirect")

all_registries = (
    start_registry, commands_registry, search_registry, callback_registry,
    inline_registry, admin_registry, clones_registry, lang_registry, donate_registry,
    redirect_registry,
)


def attach_shared_handlers(client) -> None:
    for registry in (
        start_registry, commands_registry, search_registry,
        callback_registry, inline_registry, lang_registry, redirect_registry,
    ):
        registry.attach(client)
