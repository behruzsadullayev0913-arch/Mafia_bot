from __future__ import annotations

import asyncio
import logging
import os

from aiohttp import web
from dotenv import load_dotenv
from telegram import BotCommand, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    ChatMemberHandler,
    CommandHandler,
)

from handlers import (
    _resolve_day,
    _resolve_night,
    addhost_command,
    admin_command,
    buy_role_callback,
    chat_language_callback,
    game_callback,
    game_command,
    gem_exchange_callback,
    gotogroup_callback,
    host_control_callback,
    hosts_command,
    language_selected_callback,
    leave_game_callback,
    menu_callback,
    my_chat_member_handler,
    night_action_callback,
    night_action_for_role,
    night_group_callback,
    profile_command,
    removehost_command,
    role_detail_callback,
    setchat_command,
    shop_buy_callback,
    start_command,
    start_game_from_lobby,
    stopgame_command,
    vote_callback,
)
from storage import UserStorage
from webapp import create_webapp

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def _post_init(application: Application) -> None:
    """Register bot slash commands in Telegram so autocomplete shows them."""
    commands = [
        BotCommand("start", "Botni ishga tushirish / Asosiy menyu"),
        BotCommand("profile", "Mening profilim"),
        BotCommand("game", "Guruhda Mafia o'yinini boshlash"),
        BotCommand("stopgame", "Faol o'yinni to'xtatish"),
        BotCommand("admin", "Admin panel"),
        BotCommand("addhost", "Admin: o'yin boshlovchi qo'shish"),
        BotCommand("removehost", "Admin: o'yin boshlovchini olish"),
        BotCommand("hosts", "Admin: boshlovchilar ro'yxati"),
        BotCommand("setchat", "Admin: guruh havolasini ulash"),
    ]
    await application.bot.set_my_commands(commands)


def build_application(token: str, db_path: str = "mafia_bot.db") -> Application:
    """Create and configure the Telegram bot Application."""
    application = (
        Application.builder().token(token).post_init(_post_init).build()
    )
    application.bot_data["storage"] = UserStorage(db_path=db_path)

    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("profile", profile_command))
    application.add_handler(CommandHandler("admin", admin_command))
    application.add_handler(CommandHandler("addhost", addhost_command))
    application.add_handler(CommandHandler("removehost", removehost_command))
    application.add_handler(CommandHandler("hosts", hosts_command))
    application.add_handler(CommandHandler("setchat", setchat_command))
    application.add_handler(CommandHandler("game", game_command))
    application.add_handler(CommandHandler("stopgame", stopgame_command))
    application.add_handler(
        ChatMemberHandler(
            my_chat_member_handler, ChatMemberHandler.MY_CHAT_MEMBER
        )
    )
    application.add_handler(
        CallbackQueryHandler(
            language_selected_callback, pattern=r"^lang:(ru|en|uz)$"
        )
    )
    application.add_handler(
        CallbackQueryHandler(
            chat_language_callback, pattern=r"^chatlang:(ru|en|uz)$"
        )
    )
    application.add_handler(
        CallbackQueryHandler(
            menu_callback,
            pattern=r"^menu:(main|language|profile|roles|shop|buy_role|rules|enter_chat|add_to_chat)$",
        )
    )
    application.add_handler(
        CallbackQueryHandler(shop_buy_callback, pattern=r"^buy:[a-z_]+$")
    )
    application.add_handler(
        CallbackQueryHandler(gem_exchange_callback, pattern=r"^gem:exchange$")
    )
    application.add_handler(
        CallbackQueryHandler(
            buy_role_callback, pattern=r"^buyrole:(don|detective|doctor|maniac)$"
        )
    )
    application.add_handler(
        CallbackQueryHandler(role_detail_callback, pattern=r"^role:[a-z_]+$")
    )
    application.add_handler(
        CallbackQueryHandler(
            game_callback, pattern=r"^game:(join|leave|start|cancel)$"
        )
    )
    application.add_handler(
        CallbackQueryHandler(gotogroup_callback, pattern=r"^gotogroup:-?\d+$")
    )
    application.add_handler(
        CallbackQueryHandler(
            host_control_callback, pattern=r"^host:(start|cancel|addbot):-?\d+$"
        )
    )
    application.add_handler(
        CallbackQueryHandler(
            leave_game_callback, pattern=r"^(leave|rejoin):-?\d+$"
        )
    )
    application.add_handler(
        CallbackQueryHandler(
            night_action_callback,
            pattern=r"^night:(kill|maniac_kill|heal|check|block|defend|guard|interview|visit):-?\d+:-?\d+$",
        )
    )
    application.add_handler(
        CallbackQueryHandler(
            night_group_callback, pattern=r"^night_group:-?\d+:-?\d+$"
        )
    )
    application.add_handler(
        CallbackQueryHandler(
            vote_callback, pattern=r"^vote:-?\d+:(-?\d+|skip)$"
        )
    )
    return application


async def _run_bot_and_webapp(token: str, db_path: str, port: int) -> None:
    application = build_application(token=token, db_path=db_path)

    webapp = create_webapp(
        application=application,
        bot_token=token,
        resolve_night_cb=_resolve_night,
        resolve_day_cb=_resolve_day,
        night_action_for_role_cb=night_action_for_role,
        start_game_cb=start_game_from_lobby,
    )
    runner = web.AppRunner(webapp)
    await runner.setup()
    site = web.TCPSite(runner, host="0.0.0.0", port=port)
    await site.start()
    logger.info("Mafia Mini App server http://0.0.0.0:%s da ishga tushdi", port)

    await application.initialize()
    await application.start()
    await application.updater.start_polling(
        bootstrap_retries=-1,
        allowed_updates=Update.ALL_TYPES,
    )
    logger.info("Mafia host-bot ishga tushmoqda...")

    stop_event = asyncio.Event()
    try:
        await stop_event.wait()
    finally:
        await application.updater.stop()
        await application.stop()
        await application.shutdown()
        await runner.cleanup()


def main() -> None:
    load_dotenv()
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError(
            "BOT_TOKEN topilmadi. .env fayliga BOT_TOKEN=... ko'rinishida bot tokenini kiriting."
        )

    db_path = os.getenv("DB_PATH", "mafia_bot.db").strip() or "mafia_bot.db"
    port = int(os.getenv("PORT", "8080"))
    try:
        asyncio.run(_run_bot_and_webapp(token=token, db_path=db_path, port=port))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
