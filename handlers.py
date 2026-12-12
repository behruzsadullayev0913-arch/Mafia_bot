from __future__ import annotations

import asyncio
import html
import os
import random
from collections import Counter
from typing import Any, Dict, Optional

from telegram import ChatMemberUpdated, ChatPermissions, Update
from telegram.constants import ChatMemberStatus, ChatType, ParseMode
from telegram.error import BadRequest, Forbidden
from telegram.ext import ContextTypes

from keyboards import (
    build_back_keyboard,
    build_buy_role_keyboard,
    build_game_lobby_keyboard,
    build_go_to_group_keyboard,
    build_group_night_keyboard,
    build_host_control_keyboard,
    build_language_keyboard,
    build_main_menu_keyboard,
    build_night_action_keyboard,
    build_roles_keyboard,
    build_shop_keyboard,
    build_vote_keyboard,
)
from locales import get_role_info, get_shop_item, get_text
from storage import UserStorage


def _get_storage(context: ContextTypes.DEFAULT_TYPE) -> UserStorage:
    return context.bot_data["storage"]


def _get_game_chat_url(storage: Optional[UserStorage] = None) -> Optional[str]:
    url = os.getenv("GAME_CHAT_URL", "").strip()
    if url:
        return url
    if storage is not None:
        saved = storage.get_latest_chat_url()
        if saved:
            return saved
    return None


async def _safe_edit_text(
    update: Update,
    text: str,
    reply_markup,
    parse_mode: Optional[str] = None,
) -> None:
    query = update.callback_query
    if query is None:
        return
    try:
        await query.edit_message_text(
            text=text,
            reply_markup=reply_markup,
            parse_mode=parse_mode,
        )
    except BadRequest as exc:
        if "Message is not modified" not in str(exc):
            raise


def _build_profile_text(user, fallback_name: str) -> str:
    display_name = user.full_name or fallback_name or "Player"
    next_role_label = ""
    if user.next_role:
        r_info = get_role_info(user.next_role, user.language)
        next_role_label = r_info["label"] if r_info else user.next_role
    return get_text("profile_text", user.language).format(
        user_id=user.user_id,
        full_name=html.escape(display_name),
        dollar=user.dollar,
        almex_coin=user.almex_coin,
        olmos=user.olmos,
        himoya=user.himoya,
        qotildan_himoya=user.qotildan_himoya,
        ovoz_himoya=user.ovoz_himoya,
        miltiq=user.miltiq,
        maska=user.maska,
        soxta_hujjat=user.soxta_hujjat,
        verbena_giyohi=user.verbena_giyohi,
        temir_qalqon=user.temir_qalqon,
        next_role=html.escape(next_role_label),
        games_played=user.games_played,
        wins=user.wins,
    )


async def profile_command(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Handle /profile command by showing the user's Mafia profile."""
    if update.message is None or update.effective_user is None:
        return
    storage = _get_storage(context)
    user = storage.get_or_create_user(
        update.effective_user.id,
        full_name=update.effective_user.full_name or "",
        username=update.effective_user.username,
    )
    text = _build_profile_text(user, update.effective_user.full_name or "Player")
    await update.message.reply_text(
        text=text,
        reply_markup=build_back_keyboard(user.language),
        parse_mode=ParseMode.HTML,
    )


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show the 3-language selector only on first /start; otherwise show main menu."""
    if update.message is None or update.effective_user is None:
        return

    storage = _get_storage(context)
    user_id = update.effective_user.id
    existing_user = storage.get_user(user_id)
    lang = existing_user.language if existing_user else "en"

    if update.effective_chat and update.effective_chat.type != ChatType.PRIVATE:
        chat_lang = storage.get_chat_language(update.effective_chat.id)
        if chat_lang is None:
            await update.message.reply_text(
                text=get_text("choose_language", lang),
                reply_markup=build_language_keyboard(prefix="chatlang"),
            )
            return
        await update.message.reply_text(get_text("added_to_group", chat_lang))
        return

    if existing_user is None:
        storage.get_or_create_user(
            user_id,
            full_name=update.effective_user.full_name or "",
            username=update.effective_user.username,
        )
        await update.message.reply_text(
            text=get_text("choose_language", lang),
            reply_markup=build_language_keyboard(),
        )
        return

    user = storage.get_or_create_user(
        user_id,
        full_name=update.effective_user.full_name or "",
        username=update.effective_user.username,
    )

    if context.args and context.args[0].startswith("join_"):
        chat_id_str = context.args[0].removeprefix("join_")
        try:
            group_chat_id = int(chat_id_str)
        except ValueError:
            group_chat_id = None
        if group_chat_id is not None:
            games = context.bot_data.setdefault("games", {})
            lobby = games.get(group_chat_id)
            if lobby is not None and lobby.get("phase") not in ("night", "day"):
                players: Dict[int, str] = lobby["players"]
                if user_id not in players:
                    players[user_id] = update.effective_user.full_name or "Player"
                    lobby_msg_id = lobby.get("lobby_msg_id")
                    group_lang = storage.get_chat_language(group_chat_id) or "en"
                    if lobby_msg_id:
                        try:
                            await context.bot.edit_message_text(
                                chat_id=group_chat_id,
                                message_id=lobby_msg_id,
                                text=_format_lobby_text(group_lang, players),
                                reply_markup=build_game_lobby_keyboard(group_lang),
                                parse_mode=ParseMode.HTML,
                            )
                        except BadRequest:
                            pass
                group_url = lobby.get("group_url") or ""
                kb = build_go_to_group_keyboard(
                    user.language, group_url, group_chat_id
                )
                await update.message.reply_text(
                    text=get_text("game_joined", user.language),
                    reply_markup=kb,
                )
                return

    await update.message.reply_text(
        text=get_text("main_menu", user.language),
        reply_markup=build_main_menu_keyboard(
            lang=user.language,
            bot_username=context.bot.username,
            game_chat_url=_get_game_chat_url(storage),
        ),
    )


async def language_selected_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Save chosen language and show the main Mafia host-bot menu."""
    query = update.callback_query
    if query is None or query.data is None or update.effective_user is None:
        return

    await query.answer()
    _, lang_code = query.data.split(":", maxsplit=1)

    storage = _get_storage(context)
    lang = storage.set_language(
        update.effective_user.id,
        lang_code,
        full_name=update.effective_user.full_name or "",
        username=update.effective_user.username,
    )

    await _safe_edit_text(
        update=update,
        text=get_text("main_menu", lang),
        reply_markup=build_main_menu_keyboard(
            lang=lang,
            bot_username=context.bot.username,
            game_chat_url=_get_game_chat_url(storage),
        ),
    )


async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle main menu navigation buttons."""
    query = update.callback_query
    if query is None or query.data is None or update.effective_user is None:
        return

    await query.answer()
    _, action = query.data.split(":", maxsplit=1)

    storage = _get_storage(context)
    user = storage.get_or_create_user(
        update.effective_user.id,
        full_name=update.effective_user.full_name or "",
        username=update.effective_user.username,
    )
    lang = user.language

    if action == "main":
        await _safe_edit_text(
            update=update,
            text=get_text("main_menu", lang),
            reply_markup=build_main_menu_keyboard(
                lang=lang,
                bot_username=context.bot.username,
                game_chat_url=_get_game_chat_url(),
            ),
        )
        return

    if action == "language":
        await _safe_edit_text(
            update=update,
            text=get_text("choose_language", lang),
            reply_markup=build_language_keyboard(),
        )
        return

    if action == "profile":
        text = _build_profile_text(
            user, update.effective_user.full_name or "Player"
        )
        await _safe_edit_text(
            update=update,
            text=text,
            reply_markup=build_back_keyboard(lang),
            parse_mode=ParseMode.HTML,
        )
        return

    if action == "roles":
        await _safe_edit_text(
            update=update,
            text=get_text("roles_list_text", lang),
            reply_markup=build_roles_keyboard(lang),
            parse_mode=ParseMode.HTML,
        )
        return

    if action == "shop":
        await _safe_edit_text(
            update=update,
            text=get_text("shop_text", lang).format(
                dollar=user.dollar,
                olmos=user.olmos,
            ),
            reply_markup=build_shop_keyboard(lang),
            parse_mode=ParseMode.HTML,
        )
        return

    if action == "buy_role":
        await _safe_edit_text(
            update=update,
            text=get_text("shop_choose_role", lang),
            reply_markup=build_buy_role_keyboard(lang),
            parse_mode=ParseMode.HTML,
        )
        return

    if action == "rules":
        await _safe_edit_text(
            update=update,
            text=get_text("rules_text", lang),
            reply_markup=build_back_keyboard(lang),
            parse_mode=ParseMode.HTML,
        )
        return

    if action == "enter_chat":
        await _safe_edit_text(
            update=update,
            text=get_text("enter_chat_no_link", lang),
            reply_markup=build_back_keyboard(lang),
            parse_mode=ParseMode.HTML,
        )
        return

    if action == "add_to_chat":
        await _safe_edit_text(
            update=update,
            text=get_text("added_to_group", lang),
            reply_markup=build_back_keyboard(lang),
        )


async def role_detail_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Show description for a selected role with a Back button to the roles list."""
    query = update.callback_query
    if query is None or query.data is None or update.effective_user is None:
        return

    await query.answer()
    _, role_key = query.data.split(":", maxsplit=1)

    storage = _get_storage(context)
    user = storage.get_or_create_user(
        update.effective_user.id,
        full_name=update.effective_user.full_name or "",
        username=update.effective_user.username,
    )
    lang = user.language
    role_info = get_role_info(role_key, lang)
    if role_info is None:
        return

    text = f"<b>{html.escape(role_info['label'])}</b>\n\n{html.escape(role_info['desc'])}"
    await _safe_edit_text(
        update=update,
        text=text,
        reply_markup=build_back_keyboard(lang, target="menu:roles"),
        parse_mode=ParseMode.HTML,
    )


async def shop_buy_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Handle purchasing an item from the Shop."""
    query = update.callback_query
    if query is None or query.data is None or update.effective_user is None:
        return

    _, item_key = query.data.split(":", maxsplit=1)
    storage = _get_storage(context)
    user = storage.get_or_create_user(
        update.effective_user.id,
        full_name=update.effective_user.full_name or "",
        username=update.effective_user.username,
    )
    lang = user.language
    item = get_shop_item(item_key, lang)
    if item is None:
        await query.answer()
        return

    price, item_name = item
    if not storage.buy_shop_item(user.user_id, item_key, price):
        await query.answer(
            get_text("shop_not_enough", lang).format(price=price),
            show_alert=True,
        )
        return

    updated_user = storage.get_or_create_user(user.user_id)
    await query.answer(
        get_text("shop_bought", lang).format(item=item_name, price=price),
        show_alert=True,
    )
    await _safe_edit_text(
        update=update,
        text=get_text("shop_text", lang).format(
            dollar=updated_user.dollar,
            olmos=updated_user.olmos,
        ),
        reply_markup=build_shop_keyboard(lang),
        parse_mode=ParseMode.HTML,
    )


async def gem_exchange_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Exchange 1 Olmos for 200 Dollars."""
    query = update.callback_query
    if query is None or update.effective_user is None:
        return

    storage = _get_storage(context)
    user = storage.get_or_create_user(
        update.effective_user.id,
        full_name=update.effective_user.full_name or "",
        username=update.effective_user.username,
    )
    lang = user.language
    if not storage.exchange_olmos_for_dollars(user.user_id):
        await query.answer(
            get_text("shop_not_enough_gem", lang), show_alert=True
        )
        return

    updated_user = storage.get_or_create_user(user.user_id)
    await query.answer(get_text("shop_exchanged_gem", lang), show_alert=True)
    await _safe_edit_text(
        update=update,
        text=get_text("shop_text", lang).format(
            dollar=updated_user.dollar,
            olmos=updated_user.olmos,
        ),
        reply_markup=build_shop_keyboard(lang),
        parse_mode=ParseMode.HTML,
    )


async def buy_role_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Reserve a specific role for the next game by spending 1 Olmos."""
    query = update.callback_query
    if query is None or query.data is None or update.effective_user is None:
        return

    _, role_key = query.data.split(":", maxsplit=1)
    storage = _get_storage(context)
    user = storage.get_or_create_user(
        update.effective_user.id,
        full_name=update.effective_user.full_name or "",
        username=update.effective_user.username,
    )
    lang = user.language
    if not storage.buy_next_role_with_olmos(user.user_id, role_key):
        await query.answer(
            get_text("shop_not_enough_gem", lang), show_alert=True
        )
        return

    role_info = get_role_info(role_key, lang)
    role_label = role_info["label"] if role_info else role_key
    updated_user = storage.get_or_create_user(user.user_id)
    await query.answer(
        get_text("shop_role_bought", lang).format(role=role_label),
        show_alert=True,
    )
    await _safe_edit_text(
        update=update,
        text=get_text("shop_text", lang).format(
            dollar=updated_user.dollar,
            olmos=updated_user.olmos,
        ),
        reply_markup=build_shop_keyboard(lang),
        parse_mode=ParseMode.HTML,
    )


async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /admin command for bot administrators."""
    if update.message is None or update.effective_user is None:
        return

    storage = _get_storage(context)
    user = storage.get_or_create_user(
        update.effective_user.id,
        full_name=update.effective_user.full_name or "",
        username=update.effective_user.username,
    )
    if not user.is_admin:
        await update.message.reply_text(get_text("admin_denied", user.language))
        return

    await update.message.reply_text(
        text=get_text("admin_panel", user.language).format(
            total_users=storage.count_users()
        ),
        parse_mode=ParseMode.HTML,
    )


async def _set_host_command(
    update: Update, context: ContextTypes.DEFAULT_TYPE, grant: bool
) -> None:
    if update.message is None or update.effective_user is None:
        return
    storage = _get_storage(context)
    admin_user = storage.get_or_create_user(
        update.effective_user.id,
        full_name=update.effective_user.full_name or "",
        username=update.effective_user.username,
    )
    if not admin_user.is_admin:
        await update.message.reply_text(
            get_text("admin_denied", admin_user.language)
        )
        return

    target_arg = " ".join(context.args or []).strip()
    if not target_arg and update.message.reply_to_message:
        reply_msg = update.message.reply_to_message
        if reply_msg.from_user is not None:
            storage.get_or_create_user(
                reply_msg.from_user.id,
                full_name=getattr(reply_msg.from_user, "full_name", "") or "",
                username=getattr(reply_msg.from_user, "username", None),
            )
            target_arg = str(reply_msg.from_user.id)

    if not target_arg and getattr(update.message, "external_reply", None):
        origin = update.message.external_reply.origin
        sender_user = getattr(origin, "sender_user", None)
        if sender_user is not None:
            storage.get_or_create_user(
                sender_user.id,
                full_name=getattr(sender_user, "full_name", "") or "",
                username=getattr(sender_user, "username", None),
            )
            target_arg = str(sender_user.id)
        else:
            sender_name = getattr(origin, "sender_user_name", None)
            if sender_name:
                target_arg = sender_name

    if not target_arg and getattr(update.message, "entities", None):
        for ent in update.message.entities:
            ent_user = getattr(ent, "user", None)
            if ent_user is not None:
                storage.get_or_create_user(
                    ent_user.id,
                    full_name=getattr(ent_user, "full_name", "") or "",
                    username=getattr(ent_user, "username", None),
                )
                target_arg = str(ent_user.id)
                break

    if not target_arg:
        await update.message.reply_text(
            get_text("admin_host_usage", admin_user.language)
        )
        return

    resolved = storage.set_host_permission(target_arg, grant)
    if not resolved:
        await update.message.reply_text(
            get_text("admin_host_usage", admin_user.language)
        )
        return

    msg_key = "admin_host_added" if grant else "admin_host_removed"
    await update.message.reply_text(
        text=get_text(msg_key, admin_user.language).format(
            target=html.escape(resolved)
        ),
        parse_mode=ParseMode.HTML,
    )


async def addhost_command(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Admin command: /addhost <user_id or @username> (or reply)."""
    await _set_host_command(update, context, grant=True)


async def removehost_command(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Admin command: /removehost <user_id or @username> (or reply)."""
    await _set_host_command(update, context, grant=False)


async def setchat_command(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Admin command: /setchat <https://t.me/...> to save group link."""
    if update.message is None or update.effective_user is None or update.effective_chat is None:
        return
    storage = _get_storage(context)
    admin_user = storage.get_or_create_user(
        update.effective_user.id,
        full_name=update.effective_user.full_name or "",
        username=update.effective_user.username,
    )
    if not admin_user.is_admin:
        await update.message.reply_text(
            get_text("admin_denied", admin_user.language)
        )
        return

    url = " ".join(context.args or []).strip()
    if not (url.startswith("https://t.me/") or url.startswith("http://t.me/")):
        await update.message.reply_text(
            get_text("admin_setchat_usage", admin_user.language)
        )
        return

    storage.set_chat_url(update.effective_chat.id, url)
    await update.message.reply_text(
        get_text("admin_setchat_saved", admin_user.language).format(url=url)
    )


async def setarena_command(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Admin command: /setarena [https://t.me/...] to set current group as Mafia Arena."""
    if update.message is None or update.effective_user is None or update.effective_chat is None:
        return
    if update.effective_chat.type == ChatType.PRIVATE:
        return
    storage = _get_storage(context)
    admin_user = storage.get_or_create_user(
        update.effective_user.id,
        full_name=update.effective_user.full_name or "",
        username=update.effective_user.username,
    )
    if not admin_user.is_admin:
        await update.message.reply_text(
            get_text("admin_denied", admin_user.language)
        )
        return

    chat_id = update.effective_chat.id
    url = " ".join(context.args or []).strip()
    if not url:
        chat_username = getattr(update.effective_chat, "username", None)
        if chat_username:
            url = f"https://t.me/{chat_username}"
        else:
            url = getattr(update.effective_chat, "invite_link", None) or ""
            if not url:
                try:
                    url = await context.bot.export_chat_invite_link(chat_id)
                except (BadRequest, Forbidden):
                    url = _get_game_chat_url(storage) or ""

    if storage.get_chat_language(chat_id) is None:
        storage.set_chat_language(chat_id, admin_user.language)
    if url:
        storage.set_chat_url(chat_id, url)
    storage.set_arena_chat(chat_id, url)
    await update.message.reply_text(
        text=get_text("admin_setarena_saved", admin_user.language),
        parse_mode=ParseMode.HTML,
    )


async def hosts_command(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Admin command: /hosts to list authorized game starters."""
    if update.message is None or update.effective_user is None:
        return
    storage = _get_storage(context)
    admin_user = storage.get_or_create_user(
        update.effective_user.id,
        full_name=update.effective_user.full_name or "",
        username=update.effective_user.username,
    )
    if not admin_user.is_admin:
        await update.message.reply_text(
            get_text("admin_denied", admin_user.language)
        )
        return

    hosts = storage.list_hosts()
    lines = [
        f"• <code>{h.user_id}</code> — {html.escape(h.full_name or h.username or 'User')}"
        for h in hosts
    ]
    await update.message.reply_text(
        text=get_text("admin_hosts_list", admin_user.language).format(
            hosts="\n".join(lines) if lines else "—"
        ),
        parse_mode=ParseMode.HTML,
    )


def _format_lobby_text(lang: str, players: Dict[int, str]) -> str:
    if players:
        player_lines = "\n".join(
            f"{idx}. {html.escape(name)}"
            for idx, name in enumerate(players.values(), start=1)
        )
    else:
        player_lines = get_text("game_no_players", lang)
    return get_text("game_lobby_text", lang).format(
        count=len(players),
        players=player_lines,
    )


def _assign_roles(player_count: int) -> list[str]:
    base = ["don", "detective", "doctor", "townie"]
    extra_pool = [
        "mafia",
        "maniac",
        "hooker",
        "lawyer",
        "bodyguard",
        "mayor",
        "suicide",
        "kamikaze",
        "lucky",
        "sergeant",
        "journalist",
        "hobo",
    ]
    roles = base[:player_count]
    idx = 0
    while len(roles) < player_count:
        roles.append(extra_pool[idx % len(extra_pool)])
        idx += 1
    random.shuffle(roles)
    return roles


async def my_chat_member_handler(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Ask for group language as soon as the bot is added to a group."""
    cmu: Optional[ChatMemberUpdated] = update.my_chat_member
    if cmu is None:
        return
    if cmu.chat.type not in (ChatType.GROUP, ChatType.SUPERGROUP):
        return

    old_status = cmu.old_chat_member.status
    new_status = cmu.new_chat_member.status
    was_absent = old_status in (ChatMemberStatus.LEFT, ChatMemberStatus.BANNED)
    is_present = new_status in (
        ChatMemberStatus.MEMBER,
        ChatMemberStatus.ADMINISTRATOR,
    )
    if not (was_absent and is_present):
        return

    await context.bot.send_message(
        chat_id=cmu.chat.id,
        text=get_text("choose_language", "en"),
        reply_markup=build_language_keyboard(prefix="chatlang"),
    )


async def chat_language_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Save the selected group language and prompt /game."""
    query = update.callback_query
    if query is None or query.data is None or update.effective_chat is None:
        return

    await query.answer()
    _, lang_code = query.data.split(":", maxsplit=1)
    storage = _get_storage(context)
    lang = storage.set_chat_language(update.effective_chat.id, lang_code)

    await _safe_edit_text(
        update=update,
        text=get_text("group_language_saved", lang),
        reply_markup=None,
        parse_mode=ParseMode.HTML,
    )


async def game_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Start Mafia game registration in a group (after language is chosen)."""
    if update.message is None or update.effective_chat is None:
        return

    storage = _get_storage(context)
    if update.effective_chat.type == ChatType.PRIVATE:
        user_lang = (
            storage.get_language(update.effective_user.id)
            if update.effective_user
            else "en"
        )
        await update.message.reply_text(get_text("game_group_only", user_lang))
        return

    chat_id = update.effective_chat.id
    lang = storage.get_chat_language(chat_id)
    if lang is None:
        await update.message.reply_text(
            text=get_text("choose_language", "en"),
            reply_markup=build_language_keyboard(prefix="chatlang"),
        )
        return

    if update.effective_user is not None:
        caller = storage.get_or_create_user(
            update.effective_user.id,
            full_name=update.effective_user.full_name or "",
            username=update.effective_user.username,
        )
        if not (caller.is_admin or caller.can_host):
            await update.message.reply_text(
                get_text("game_not_authorized", lang)
            )
            return

    games = context.bot_data.setdefault("games", {})
    if chat_id in games:
        await update.message.reply_text(get_text("game_already_running", lang))
        return

    players: Dict[int, str] = {}
    host_id: Optional[int] = (
        update.effective_user.id if update.effective_user else None
    )

    lobby_msg = await update.message.reply_text(
        text=_format_lobby_text(lang, players),
        reply_markup=build_game_lobby_keyboard(lang),
        parse_mode=ParseMode.HTML,
    )
    try:
        await context.bot.pin_chat_message(
            chat_id=chat_id,
            message_id=lobby_msg.message_id,
            disable_notification=True,
        )
    except (BadRequest, Forbidden):
        pass

    chat_username = getattr(update.effective_chat, "username", None)
    if chat_username:
        group_url = f"https://t.me/{chat_username}/{lobby_msg.message_id}"
        storage.set_chat_url(chat_id, f"https://t.me/{chat_username}")
    else:
        cid_str = str(chat_id)
        if cid_str.startswith("-100"):
            group_url = f"https://t.me/c/{cid_str[4:]}/{lobby_msg.message_id}"
            saved_invite = storage.get_chat_url(chat_id)
            export_fn = getattr(context.bot, "export_chat_invite_link", None)
            if not saved_invite and export_fn is not None:
                try:
                    inv = await export_fn(chat_id)
                    if inv:
                        storage.set_chat_url(chat_id, inv)
                except (BadRequest, Forbidden):
                    pass
        else:
            group_url = (
                storage.get_chat_url(chat_id)
                or getattr(update.effective_chat, "invite_link", None)
                or ""
            )
            get_chat_fn = getattr(context.bot, "get_chat", None)
            if not group_url and get_chat_fn is not None:
                try:
                    full_chat = await get_chat_fn(chat_id)
                    group_url = getattr(full_chat, "invite_link", None) or ""
                except (BadRequest, Forbidden):
                    group_url = ""
            export_fn = getattr(context.bot, "export_chat_invite_link", None)
            if not group_url and export_fn is not None:
                try:
                    group_url = await export_fn(chat_id)
                except (BadRequest, Forbidden):
                    group_url = _get_game_chat_url(storage) or ""
            elif not group_url:
                group_url = _get_game_chat_url(storage) or ""
            if group_url:
                storage.set_chat_url(chat_id, group_url)

    arena_id, arena_url = storage.get_arena_chat()
    if arena_url:
        group_url = arena_url

    games[chat_id] = {
        "players": players,
        "host_id": host_id,
        "lobby_msg_id": lobby_msg.message_id,
        "group_url": group_url,
        "chat_title": getattr(update.effective_chat, "title", "") or "Group",
    }

    if host_id is not None:
        host_lang = storage.get_language(host_id)
        try:
            await context.bot.send_message(
                chat_id=host_id,
                text=get_text("game_host_dm_controls", host_lang),
                reply_markup=build_host_control_keyboard(host_lang, chat_id),
                parse_mode=ParseMode.HTML,
            )
        except (Forbidden, BadRequest):
            pass


async def game_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle Join / Start / Cancel buttons in a group Mafia lobby."""
    query = update.callback_query
    if (
        query is None
        or query.data is None
        or update.effective_chat is None
        or update.effective_user is None
    ):
        return

    _, action = query.data.split(":", maxsplit=1)
    chat_id = update.effective_chat.id
    storage = _get_storage(context)
    lang = storage.get_chat_language(chat_id) or "en"
    games = context.bot_data.setdefault("games", {})
    lobby = games.get(chat_id)

    if lobby is None:
        await query.answer()
        return

    players: Dict[int, str] = lobby["players"]

    if action == "join":
        uid = update.effective_user.id
        already_joined = uid in players
        if not already_joined:
            players[uid] = update.effective_user.full_name or "Player"
            await _safe_edit_text(
                update=update,
                text=_format_lobby_text(lang, players),
                reply_markup=build_game_lobby_keyboard(lang),
                parse_mode=ParseMode.HTML,
            )

        bot_username = getattr(context.bot, "username", None)
        if bot_username:
            try:
                await query.answer(
                    url=f"https://t.me/{bot_username}?start=join_{chat_id}"
                )
                return
            except BadRequest:
                pass

        if not already_joined:
            plang = storage.get_language(uid)
            group_url = lobby.get("group_url") or ""
            kb = build_go_to_group_keyboard(plang, group_url, chat_id)
            try:
                await context.bot.send_message(
                    chat_id=uid,
                    text=get_text("game_joined", plang),
                    reply_markup=kb,
                )
            except (Forbidden, BadRequest):
                pass
        await query.answer(get_text("game_joined", lang))
        return

    if action == "leave":
        uid = update.effective_user.id
        if uid in players:
            players.pop(uid, None)
            await query.answer(get_text("game_left", lang))
            await _safe_edit_text(
                update=update,
                text=_format_lobby_text(lang, players),
                reply_markup=build_game_lobby_keyboard(lang),
                parse_mode=ParseMode.HTML,
            )
        else:
            await query.answer()
        return

    if action == "cancel":
        host_id = lobby.get("host_id")
        if host_id is not None and update.effective_user.id != host_id:
            await query.answer(
                get_text("game_host_only", lang), show_alert=True
            )
            return
        games.pop(chat_id, None)
        await query.answer()
        await _safe_edit_text(
            update=update,
            text=get_text("game_cancelled", lang),
            reply_markup=None,
        )
        return

    if action == "addbot":
        if lobby.get("phase") in ("night", "day"):
            await query.answer()
            return
        bot_num = sum(1 for pid in players if pid < 0) + 1
        fake_id = -10000 - bot_num
        players[fake_id] = f"🤖 Bot-{bot_num}"
        await query.answer(get_text("game_bot_added", lang))
        if lobby_msg_id:
            try:
                await context.bot.edit_message_text(
                    chat_id=chat_id,
                    message_id=lobby_msg_id,
                    text=_format_lobby_text(lang, players),
                    reply_markup=build_game_lobby_keyboard(lang),
                    parse_mode=ParseMode.HTML,
                )
            except BadRequest:
                pass
        return

    if action == "start":
        host_id = lobby.get("host_id")
        if host_id is not None and update.effective_user.id != host_id:
            await query.answer(
                get_text("game_host_only", lang), show_alert=True
            )
            return
        if len(players) < 4:
            await query.answer(
                get_text("game_need_players", lang), show_alert=True
            )
            return

        await query.answer()
        assigned_roles = _assign_roles(len(players))
        roles_map: Dict[int, str] = {}
        for player_id, default_role in zip(players.keys(), assigned_roles):
            reserved_role = storage.consume_next_role(player_id) if player_id > 0 else ""
            role_key = reserved_role or default_role
            roles_map[player_id] = role_key
            if player_id < 0:
                continue
            player_lang = storage.get_language(player_id)
            role_info = get_role_info(role_key, player_lang)
            if role_info:
                try:
                    await context.bot.send_message(
                        chat_id=player_id,
                        text=get_text("game_your_role", player_lang).format(
                            role=html.escape(role_info["label"]),
                            desc=html.escape(role_info["desc"]),
                        ),
                        parse_mode=ParseMode.HTML,
                    )
                except (Forbidden, BadRequest):
                    pass

        lobby["phase"] = "night"
        lobby["roles"] = roles_map
        lobby["alive"] = set(players.keys())
        lobby["muted"] = set()
        lobby["night_kill"] = None
        lobby["night_heal"] = None
        lobby["night_acted"] = set()
        lobby["votes"] = {}
        lobby["timer_task"] = None

        await _safe_edit_text(
            update=update,
            text=get_text("game_started", lang).format(count=len(players)),
            reply_markup=None,
            parse_mode=ParseMode.HTML,
        )
        await _start_night(context, chat_id)


async def leave_game_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Handle private Leave / Rejoin toggle button for a player."""
    query = update.callback_query
    if query is None or query.data is None or update.effective_user is None:
        return

    action, chat_id_str = query.data.split(":", maxsplit=1)
    chat_id = int(chat_id_str)
    uid = update.effective_user.id
    storage = _get_storage(context)
    lang = storage.get_chat_language(chat_id) or "en"
    plang = storage.get_language(uid)
    games = context.bot_data.setdefault("games", {})
    lobby = games.get(chat_id)

    if lobby is None or lobby.get("phase") in ("night", "day"):
        await query.answer()
        return

    players: Dict[int, str] = lobby["players"]
    if action == "leave":
        players.pop(uid, None)
        status_text = get_text("game_left", plang)
        joined_now = False
    else:
        players[uid] = update.effective_user.full_name or "Player"
        status_text = get_text("game_joined", plang)
        joined_now = True

    group_url = lobby.get("group_url") or ""
    await query.answer(status_text)
    await _safe_edit_text(
        update=update,
        text=status_text,
        reply_markup=build_go_to_group_keyboard(
            plang, group_url, chat_id, joined=joined_now
        ),
    )
    lobby_msg_id = lobby.get("lobby_msg_id")
    if lobby_msg_id:
        try:
            await context.bot.edit_message_text(
                chat_id=chat_id,
                message_id=lobby_msg_id,
                text=_format_lobby_text(lang, players),
                reply_markup=build_game_lobby_keyboard(lang),
                parse_mode=ParseMode.HTML,
            )
        except BadRequest:
            pass


async def gotogroup_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Show group return hint when an invite link is unavailable."""
    query = update.callback_query
    if query is None or query.data is None or update.effective_user is None:
        return
    _, chat_id_str = query.data.split(":", maxsplit=1)
    chat_id = int(chat_id_str)
    storage = _get_storage(context)
    plang = storage.get_language(update.effective_user.id)
    lobby = context.bot_data.get("games", {}).get(chat_id, {})
    title = lobby.get("chat_title", "Group")
    await query.answer(
        get_text("game_go_to_group_hint", plang).format(title=title),
        show_alert=True,
    )


async def host_control_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Handle private Start / Cancel buttons sent to the room creator."""
    query = update.callback_query
    if query is None or query.data is None or update.effective_user is None:
        return

    _, action, chat_id_str = query.data.split(":", maxsplit=2)
    chat_id = int(chat_id_str)
    storage = _get_storage(context)
    lang = storage.get_chat_language(chat_id) or "en"
    games = context.bot_data.setdefault("games", {})
    lobby = games.get(chat_id)

    if lobby is None:
        await query.answer()
        return

    if update.effective_user.id != lobby.get("host_id"):
        await query.answer(get_text("game_host_only", lang), show_alert=True)
        return

    players: Dict[int, str] = lobby["players"]
    lobby_msg_id = lobby.get("lobby_msg_id")

    if action == "cancel":
        games.pop(chat_id, None)
        await query.answer()
        await _safe_edit_text(
            update=update,
            text=get_text("game_cancelled", lang),
            reply_markup=None,
        )
        if lobby_msg_id:
            await _unpin_and_delete_lobby(context.bot, chat_id, lobby_msg_id)
        return

    if action == "addbot":
        if lobby.get("phase") in ("night", "day"):
            await query.answer()
            return
        bot_num = sum(1 for pid in players if pid < 0) + 1
        fake_id = -10000 - bot_num
        players[fake_id] = f"🤖 Bot-{bot_num}"
        await query.answer(get_text("game_bot_added", lang))
        if lobby_msg_id:
            try:
                await context.bot.edit_message_text(
                    chat_id=chat_id,
                    message_id=lobby_msg_id,
                    text=_format_lobby_text(lang, players),
                    reply_markup=build_game_lobby_keyboard(lang),
                    parse_mode=ParseMode.HTML,
                )
            except BadRequest:
                pass
        return

    if action == "start":
        if len(players) < 4:
            await query.answer(
                get_text("game_need_players", lang), show_alert=True
            )
            return

        await query.answer()
        assigned_roles = _assign_roles(len(players))
        roles_map: Dict[int, str] = {}
        for player_id, default_role in zip(players.keys(), assigned_roles):
            reserved_role = storage.consume_next_role(player_id) if player_id > 0 else ""
            role_key = reserved_role or default_role
            roles_map[player_id] = role_key
            if player_id < 0:
                continue
            player_lang = storage.get_language(player_id)
            role_info = get_role_info(role_key, player_lang)
            if role_info:
                try:
                    await context.bot.send_message(
                        chat_id=player_id,
                        text=get_text("game_your_role", player_lang).format(
                            role=html.escape(role_info["label"]),
                            desc=html.escape(role_info["desc"]),
                        ),
                        parse_mode=ParseMode.HTML,
                    )
                except (Forbidden, BadRequest):
                    pass

        arena_id, _ = storage.get_arena_chat()
        play_chat_id = arena_id if arena_id is not None else chat_id
        play_lang = storage.get_chat_language(play_chat_id) or lang

        lobby["phase"] = "night"
        lobby["roles"] = roles_map
        lobby["alive"] = set(players.keys())
        lobby["muted"] = set()
        lobby["night_actions"] = {}
        lobby["night_acted"] = set()
        lobby["votes"] = {}
        lobby["timer_task"] = None

        started_text = get_text("game_started", play_lang).format(
            count=len(players)
        )
        await _safe_edit_text(
            update=update,
            text=started_text,
            reply_markup=None,
            parse_mode=ParseMode.HTML,
        )
        if play_chat_id != chat_id:
            games.pop(chat_id, None)
            games[play_chat_id] = lobby
            if lobby_msg_id:
                await _unpin_and_delete_lobby(
                    context.bot, chat_id, lobby_msg_id
                )
            lobby["lobby_msg_id"] = None
            await context.bot.send_message(
                chat_id=chat_id,
                text=get_text("game_moved_to_arena", lang),
                parse_mode=ParseMode.HTML,
            )
            await context.bot.send_message(
                chat_id=play_chat_id,
                text=started_text,
                parse_mode=ParseMode.HTML,
            )
        elif lobby_msg_id:
            try:
                await context.bot.edit_message_text(
                    chat_id=chat_id,
                    message_id=lobby_msg_id,
                    text=started_text,
                    parse_mode=ParseMode.HTML,
                )
            except BadRequest:
                pass
        await _start_night(context, play_chat_id)


async def _mute_player(bot, chat_id: int, user_id: int) -> None:
    """Mute an eliminated player in the group until the game ends."""
    restrict_fn = getattr(bot, "restrict_chat_member", None)
    if restrict_fn is None or user_id <= 0:
        return
    try:
        await restrict_fn(
            chat_id=chat_id,
            user_id=user_id,
            permissions=ChatPermissions(can_send_messages=False),
        )
    except (BadRequest, Forbidden):
        pass


async def _unmute_players(bot, chat_id: int, user_ids: set[int]) -> None:
    """Restore messaging permissions for all muted players when the game ends."""
    restrict_fn = getattr(bot, "restrict_chat_member", None)
    if restrict_fn is None:
        return
    full_permissions = ChatPermissions(
        can_send_messages=True,
        can_send_audios=True,
        can_send_documents=True,
        can_send_photos=True,
        can_send_videos=True,
        can_send_video_notes=True,
        can_send_voice_notes=True,
        can_send_polls=True,
        can_send_other_messages=True,
        can_add_web_page_previews=True,
    )
    for user_id in user_ids:
        if user_id <= 0:
            continue
        try:
            await restrict_fn(
                chat_id=chat_id,
                user_id=user_id,
                permissions=full_permissions,
            )
        except (BadRequest, Forbidden):
            pass


async def _kick_players_from_group(
    bot, chat_id: int, player_ids: list[int]
) -> None:
    """Remove real players from the group when the game ends (ban + unban)."""
    ban_fn = getattr(bot, "ban_chat_member", None)
    unban_fn = getattr(bot, "unban_chat_member", None)
    if ban_fn is None:
        return
    for pid in player_ids:
        if pid <= 0:
            continue
        try:
            await ban_fn(chat_id=chat_id, user_id=pid)
            if unban_fn is not None:
                await unban_fn(chat_id=chat_id, user_id=pid)
        except (BadRequest, Forbidden):
            pass


async def _unpin_and_delete_lobby(
    bot, chat_id: int, lobby_msg_id: Optional[int]
) -> None:
    """Unpin and delete the pinned lobby message when the game ends or is cancelled."""
    if not lobby_msg_id:
        return
    unpin_fn = getattr(bot, "unpin_chat_message", None)
    if unpin_fn is not None:
        try:
            await unpin_fn(chat_id=chat_id, message_id=lobby_msg_id)
        except (BadRequest, Forbidden):
            pass
    delete_fn = getattr(bot, "delete_message", None)
    if delete_fn is not None:
        try:
            await delete_fn(chat_id=chat_id, message_id=lobby_msg_id)
        except (BadRequest, Forbidden):
            pass


def _cancel_timer(game: Dict[str, Any]) -> None:
    task = game.get("timer_task")
    if task is not None and not task.done():
        task.cancel()
    game["timer_task"] = None


def check_winner(roles: Dict[int, str], alive: set[int]) -> Optional[str]:
    """Return 'town', 'mafia', 'maniac', or None if the game should continue."""
    mafia_alive = sum(
        1 for pid in alive if roles.get(pid) in ("don", "mafia")
    )
    maniac_alive = sum(
        1 for pid in alive if roles.get(pid) == "maniac"
    )
    others_alive = len(alive) - mafia_alive - maniac_alive

    if maniac_alive > 0 and mafia_alive == 0 and others_alive <= 1:
        return "maniac"
    if mafia_alive == 0 and maniac_alive == 0:
        return "town"
    if maniac_alive == 0 and mafia_alive >= others_alive:
        return "mafia"
    return None


async def _eliminate_player(
    context: ContextTypes.DEFAULT_TYPE,
    chat_id: int,
    game: Dict[str, Any],
    player_id: int,
) -> None:
    """Mark a player as eliminated and mute them in the group until the game ends."""
    game["alive"].discard(player_id)
    game.setdefault("eliminated", set()).add(player_id)
    game.setdefault("muted", set()).add(player_id)
    await _mute_player(context.bot, chat_id, player_id)


async def _finish_game(
    context: ContextTypes.DEFAULT_TYPE,
    chat_id: int,
    winner: str,
    winner_id: Optional[int] = None,
    winner_name: str = "",
) -> None:
    """Record stats and announce the winner."""
    games = context.bot_data.setdefault("games", {})
    game = games.pop(chat_id, None)
    if game is None:
        return
    _cancel_timer(game)

    storage = _get_storage(context)
    lang = storage.get_chat_language(chat_id) or "en"
    await _unmute_players(context.bot, chat_id, game.get("muted", set()))
    await _unpin_and_delete_lobby(
        context.bot, chat_id, game.get("lobby_msg_id")
    )

    roles: Dict[int, str] = game.get("roles", {})
    for pid, role_key in roles.items():
        if pid < 0:
            continue
        if winner == "suicide":
            won = pid == winner_id
        elif winner == "maniac":
            won = role_key == "maniac"
        elif winner == "mafia":
            won = role_key in ("don", "mafia", "lawyer")
        else:
            won = role_key not in ("don", "mafia", "lawyer", "maniac", "suicide")
        storage.record_game_result(pid, won=won)

    if winner == "suicide":
        text = get_text("game_win_suicide", lang).format(
            name=html.escape(winner_name or "Player")
        )
    elif winner == "maniac":
        text = get_text("game_win_maniac", lang)
    elif winner == "mafia":
        text = get_text("game_win_mafia", lang)
    else:
        text = get_text("game_win_town", lang)

    players: Dict[int, str] = game.get("players", {})
    summary_lines = []
    for pid, role_key in roles.items():
        r_info = get_role_info(role_key, lang)
        r_label = r_info["label"] if r_info else role_key
        p_name = html.escape(players.get(pid, "Player"))
        summary_lines.append(f"• {p_name} — {html.escape(r_label)}")

    if summary_lines:
        text = f"{text}\n\n🎭 <b>Roles:</b>\n" + "\n".join(summary_lines)

    await context.bot.send_message(
        chat_id=chat_id,
        text=text,
        parse_mode=ParseMode.HTML,
    )
    await _kick_players_from_group(
        context.bot, chat_id, list(game.get("players", {}).keys())
    )


async def _start_night(
    context: ContextTypes.DEFAULT_TYPE, chat_id: int
) -> None:
    games = context.bot_data.setdefault("games", {})
    game = games.get(chat_id)
    if game is None:
        return
    _cancel_timer(game)

    storage = _get_storage(context)
    lang = storage.get_chat_language(chat_id) or "en"
    game["phase"] = "night"
    game["night_actions"] = {}
    game["night_acted"] = set()
    game["expected_night_actors"] = set()

    players: Dict[int, str] = game["players"]
    alive: set[int] = game["alive"]
    roles: Dict[int, str] = game["roles"]

    detective_alive = any(
        roles.get(pid) == "detective" for pid in alive
    )
    non_mafia_targets = [
        (pid, players[pid])
        for pid in alive
        if roles.get(pid) not in ("don", "mafia")
    ]
    all_targets = [(pid, players[pid]) for pid in alive]

    role_prompt_map = {
        "doctor": ("heal", "game_night_heal_prompt"),
        "detective": ("check", "game_night_check_prompt"),
        "maniac": ("maniac_kill", "game_night_maniac_prompt"),
        "hooker": ("block", "game_night_hooker_prompt"),
        "lawyer": ("defend", "game_night_lawyer_prompt"),
        "bodyguard": ("guard", "game_night_guard_prompt"),
        "journalist": ("interview", "game_night_journalist_prompt"),
        "hobo": ("visit", "game_night_hobo_prompt"),
    }

    for pid in alive:
        role_key = roles.get(pid, "townie")
        if role_key in ("don", "mafia") and non_mafia_targets:
            action_name = "kill"
            targets = non_mafia_targets
        elif role_key == "sergeant" and not detective_alive:
            action_name = "check"
            targets = [(t_id, t_name) for t_id, t_name in all_targets if t_id != pid]
        elif role_key in role_prompt_map:
            action_name, _ = role_prompt_map[role_key]
            if action_name in ("heal", "defend", "guard"):
                targets = all_targets
            else:
                targets = [(t_id, t_name) for t_id, t_name in all_targets if t_id != pid]
        else:
            continue

        if not targets:
            continue

        if pid < 0:
            chosen_id, _ = random.choice(targets)
            game["night_actions"][pid] = (action_name, chosen_id)
            game["night_acted"].add(pid)
            continue

        game["expected_night_actors"].add(pid)

    await context.bot.send_message(
        chat_id=chat_id,
        text=get_text("game_night_started", lang),
        reply_markup=build_group_night_keyboard(chat_id, all_targets),
        parse_mode=ParseMode.HTML,
    )

    async def _night_timeout() -> None:
        await asyncio.sleep(30)
        if games.get(chat_id) is game and game.get("phase") == "night":
            await _resolve_night(context, chat_id)

    if not game["expected_night_actors"]:
        await _resolve_night(context, chat_id)
    else:
        game["timer_task"] = asyncio.create_task(_night_timeout())


def _try_save_with_items(
    storage: UserStorage, target_id: int, is_killer: bool = True
) -> bool:
    """Try consuming a protection item to save target_id from a night attack."""
    if storage.consume_item(target_id, "temir_qalqon"):
        return True
    if is_killer and storage.consume_item(target_id, "qotildan_himoya"):
        return True
    if storage.consume_item(target_id, "himoya"):
        return True
    if storage.consume_item(target_id, "miltiq"):
        return True
    return False


async def _resolve_night(
    context: ContextTypes.DEFAULT_TYPE, chat_id: int
) -> None:
    games = context.bot_data.setdefault("games", {})
    game = games.get(chat_id)
    if game is None or game.get("phase") != "night":
        return
    _cancel_timer(game)

    storage = _get_storage(context)
    lang = storage.get_chat_language(chat_id) or "en"
    actions: Dict[int, tuple[str, int]] = game.get("night_actions", {})
    roles: Dict[int, str] = game["roles"]
    alive: set[int] = game["alive"]
    players: Dict[int, str] = game["players"]

    # 1. Hooker blocks one actor (unless protected by verbena_giyohi)
    blocked_ids: set[int] = set()
    for actor_id, (act, target_id) in actions.items():
        if act == "block" and actor_id in alive:
            if not storage.consume_item(target_id, "verbena_giyohi"):
                blocked_ids.add(target_id)

    # Gather effective actions and visitors per house
    visitors: Dict[int, list[int]] = {}
    healed_ids: set[int] = set()
    defended_ids: set[int] = set()
    guard_map: Dict[int, int] = {}
    kill_attacks: list[tuple[int, int]] = []

    for actor_id, (act, target_id) in actions.items():
        if actor_id not in alive or actor_id in blocked_ids:
            continue
        if not storage.consume_item(actor_id, "maska"):
            visitors.setdefault(target_id, []).append(actor_id)
        if act == "heal":
            healed_ids.add(target_id)
        elif act == "defend":
            defended_ids.add(target_id)
        elif act == "guard":
            guard_map[target_id] = actor_id
        elif act in ("kill", "maniac_kill"):
            kill_attacks.append((actor_id, target_id))

    # 2. Detective / Sergeant / Journalist / Hobo DM results
    sergeant_ids = [pid for pid in alive if roles.get(pid) == "sergeant"]
    for actor_id, (act, target_id) in actions.items():
        if actor_id not in alive or actor_id in blocked_ids or target_id not in alive:
            continue
        plang = storage.get_language(actor_id)
        if act in ("check", "interview"):
            raw_role = roles.get(target_id, "townie")
            if target_id in defended_ids or storage.consume_item(target_id, "soxta_hujjat"):
                shown_role = "townie"
            else:
                shown_role = raw_role
            r_info = get_role_info(shown_role, plang)
            r_label = r_info["label"] if r_info else shown_role
            recipients = [actor_id] + (sergeant_ids if act == "check" else [])
            for rec_id in set(recipients):
                rec_lang = storage.get_language(rec_id)
                try:
                    await context.bot.send_message(
                        chat_id=rec_id,
                        text=get_text("game_check_result", rec_lang).format(
                            name=html.escape(players.get(target_id, "Player")),
                            role=html.escape(r_label),
                        ),
                        parse_mode=ParseMode.HTML,
                    )
                except (Forbidden, BadRequest):
                    pass
        elif act == "visit":
            vis_names = [
                html.escape(players.get(v_id, "Player"))
                for v_id in visitors.get(target_id, [])
                if v_id != actor_id
            ]
            vis_text = ", ".join(vis_names) if vis_names else "—"
            try:
                await context.bot.send_message(
                    chat_id=actor_id,
                    text=get_text("game_hobo_result", plang).format(
                        name=html.escape(players.get(target_id, "Player")),
                        visitors=vis_text,
                    ),
                    parse_mode=ParseMode.HTML,
                )
            except (Forbidden, BadRequest):
                pass

    # 3. Resolve attacks (Bodyguard redirection, Doctor heal, Lucky, Shop items, Kamikaze)
    killed_tonight: list[tuple[int, int]] = []  # (victim_id, attacker_id)
    for attacker_id, target_id in kill_attacks:
        actual_target = guard_map.get(target_id, target_id)
        if actual_target not in alive or actual_target in healed_ids:
            continue
        if roles.get(actual_target) == "lucky" and random.random() < 0.5:
            continue
        if _try_save_with_items(storage, actual_target, is_killer=True):
            await context.bot.send_message(
                chat_id=chat_id,
                text=get_text("game_item_saved", lang).format(
                    name=html.escape(players.get(actual_target, "Player"))
                ),
                parse_mode=ParseMode.HTML,
            )
            continue
        if not any(v == actual_target for v, _ in killed_tonight):
            killed_tonight.append((actual_target, attacker_id))

    if killed_tonight:
        extra_kamikaze: list[int] = []
        for victim_id, attacker_id in killed_tonight:
            await _eliminate_player(context, chat_id, game, victim_id)
            role_info = get_role_info(roles.get(victim_id, "townie"), lang)
            role_label = role_info["label"] if role_info else ""
            await context.bot.send_message(
                chat_id=chat_id,
                text=get_text("game_day_killed", lang).format(
                    name=html.escape(players.get(victim_id, "Player")),
                    role=html.escape(role_label),
                ),
                parse_mode=ParseMode.HTML,
            )
            if roles.get(victim_id) == "kamikaze" and attacker_id in game["alive"]:
                extra_kamikaze.append(attacker_id)
        for atk_id in extra_kamikaze:
            if atk_id in game["alive"]:
                await _eliminate_player(context, chat_id, game, atk_id)
                role_info = get_role_info(roles.get(atk_id, "townie"), lang)
                role_label = role_info["label"] if role_info else ""
                await context.bot.send_message(
                    chat_id=chat_id,
                    text=get_text("game_day_killed", lang).format(
                        name=html.escape(players.get(atk_id, "Player")),
                        role=html.escape(role_label),
                    ),
                    parse_mode=ParseMode.HTML,
                )
    else:
        await context.bot.send_message(
            chat_id=chat_id,
            text=get_text("game_day_peaceful", lang),
            parse_mode=ParseMode.HTML,
        )

    winner = check_winner(game["roles"], game["alive"])
    if winner:
        await _finish_game(context, chat_id, winner)
        return

    await _start_day(context, chat_id)


async def _start_day(
    context: ContextTypes.DEFAULT_TYPE, chat_id: int
) -> None:
    games = context.bot_data.setdefault("games", {})
    game = games.get(chat_id)
    if game is None:
        return
    _cancel_timer(game)

    storage = _get_storage(context)
    lang = storage.get_chat_language(chat_id) or "en"
    game["phase"] = "day"
    game["votes"] = {}

    targets = [(pid, game["players"][pid]) for pid in game["alive"]]
    for pid in game["alive"]:
        if pid < 0:
            others = [t for t in game["alive"] if t != pid]
            game["votes"][pid] = random.choice(others) if others else None

    await context.bot.send_message(
        chat_id=chat_id,
        text=f"{get_text('game_discussion_prompt', lang)}\n\n{get_text('game_vote_prompt', lang)}",
        reply_markup=build_vote_keyboard(chat_id, lang, targets),
        parse_mode=ParseMode.HTML,
    )

    async def _day_timeout() -> None:
        await asyncio.sleep(35)
        if games.get(chat_id) is game and game.get("phase") == "day":
            await _resolve_day(context, chat_id)

    game["timer_task"] = asyncio.create_task(_day_timeout())


async def _resolve_day(
    context: ContextTypes.DEFAULT_TYPE, chat_id: int
) -> None:
    games = context.bot_data.setdefault("games", {})
    game = games.get(chat_id)
    if game is None or game.get("phase") != "day":
        return
    _cancel_timer(game)

    storage = _get_storage(context)
    lang = storage.get_chat_language(chat_id) or "en"
    votes: Dict[int, Optional[int]] = game.get("votes", {})
    roles: Dict[int, str] = game["roles"]
    tally: Counter[int] = Counter()
    for voter_id, target in votes.items():
        if target is not None:
            weight = 2 if roles.get(voter_id) == "mayor" else 1
            tally[target] += weight

    lynched_id: Optional[int] = None
    if tally:
        top = tally.most_common(2)
        if len(top) == 1 or top[0][1] > top[1][1]:
            lynched_id = top[0][0]

    if lynched_id is not None and lynched_id in game["alive"]:
        if storage.consume_item(lynched_id, "ovoz_himoya"):
            await context.bot.send_message(
                chat_id=chat_id,
                text=get_text("game_vote_saved", lang).format(
                    name=html.escape(game["players"].get(lynched_id, "Player"))
                ),
                parse_mode=ParseMode.HTML,
            )
        elif roles.get(lynched_id) == "suicide":
            await _eliminate_player(context, chat_id, game, lynched_id)
            await _finish_game(
                context,
                chat_id,
                "suicide",
                winner_id=lynched_id,
                winner_name=game["players"].get(lynched_id, "Player"),
            )
            return
        else:
            await _eliminate_player(context, chat_id, game, lynched_id)
            role_info = get_role_info(roles.get(lynched_id, "townie"), lang)
            role_label = role_info["label"] if role_info else ""
            await context.bot.send_message(
                chat_id=chat_id,
                text=get_text("game_lynched", lang).format(
                    name=html.escape(game["players"].get(lynched_id, "Player")),
                    role=html.escape(role_label),
                ),
                parse_mode=ParseMode.HTML,
            )
            if roles.get(lynched_id) == "kamikaze":
                voters_for_lynched = [
                    v_id for v_id, t_id in votes.items() if t_id == lynched_id and v_id in game["alive"]
                ]
                if voters_for_lynched:
                    taken_id = voters_for_lynched[0]
                    await _eliminate_player(context, chat_id, game, taken_id)
                    t_info = get_role_info(roles.get(taken_id, "townie"), lang)
                    t_label = t_info["label"] if t_info else ""
                    await context.bot.send_message(
                        chat_id=chat_id,
                        text=get_text("game_day_killed", lang).format(
                            name=html.escape(game["players"].get(taken_id, "Player")),
                            role=html.escape(t_label),
                        ),
                        parse_mode=ParseMode.HTML,
                    )
    else:
        await context.bot.send_message(
            chat_id=chat_id,
            text=get_text("game_vote_tied", lang),
            parse_mode=ParseMode.HTML,
        )

    winner = check_winner(game["roles"], game["alive"])
    if winner:
        await _finish_game(context, chat_id, winner)
        return

    await _start_night(context, chat_id)


async def night_action_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Handle night role choices in DM."""
    query = update.callback_query
    if query is None or query.data is None or update.effective_user is None:
        return

    _, action, chat_id_str, target_str = query.data.split(":", maxsplit=3)
    chat_id = int(chat_id_str)
    target_id = int(target_str)
    actor_id = update.effective_user.id

    games = context.bot_data.setdefault("games", {})
    game = games.get(chat_id)
    if (
        game is None
        or game.get("phase") != "night"
        or actor_id not in game.get("alive", set())
    ):
        await query.answer()
        return

    game.setdefault("night_actions", {})[actor_id] = (action, target_id)
    game["night_acted"].add(actor_id)

    storage = _get_storage(context)
    plang = storage.get_language(actor_id)
    await query.answer()
    await _safe_edit_text(
        update=update,
        text=get_text("game_night_choice_saved", plang),
        reply_markup=None,
    )

    if game["expected_night_actors"].issubset(game["night_acted"]):
        await _resolve_night(context, chat_id)


async def night_group_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Handle in-group night target clicks privately per player's role."""
    query = update.callback_query
    if query is None or query.data is None or update.effective_user is None:
        return

    _, chat_id_str, target_str = query.data.split(":", maxsplit=2)
    chat_id = int(chat_id_str)
    target_id = int(target_str)
    actor_id = update.effective_user.id

    storage = _get_storage(context)
    lang = storage.get_chat_language(chat_id) or "en"
    games = context.bot_data.setdefault("games", {})
    game = games.get(chat_id)
    if game is None or game.get("phase") != "night":
        await query.answer()
        return

    if actor_id not in game.get("alive", set()):
        await query.answer(
            get_text("game_vote_alive_only", lang), show_alert=True
        )
        return

    roles: Dict[int, str] = game["roles"]
    role_key = roles.get(actor_id, "townie")
    detective_alive = any(
        roles.get(pid) == "detective" for pid in game["alive"]
    )
    role_to_action = {
        "don": "kill",
        "mafia": "kill",
        "maniac": "maniac_kill",
        "doctor": "heal",
        "detective": "check",
        "hooker": "block",
        "lawyer": "defend",
        "bodyguard": "guard",
        "journalist": "interview",
        "hobo": "visit",
    }
    if role_key == "sergeant" and not detective_alive:
        action = "check"
    else:
        action = role_to_action.get(role_key, "")

    if not action:
        await query.answer(
            get_text("game_night_sleep", lang), show_alert=True
        )
        return

    game.setdefault("night_actions", {})[actor_id] = (action, target_id)
    game["night_acted"].add(actor_id)
    target_name = game["players"].get(target_id, "Player")
    await query.answer(
        f"{get_text('game_night_choice_saved', lang)} ({target_name})",
        show_alert=True,
    )

    if game["expected_night_actors"].issubset(game["night_acted"]):
        await _resolve_night(context, chat_id)


async def vote_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Handle day voting in group chat."""
    query = update.callback_query
    if query is None or query.data is None or update.effective_user is None:
        return

    _, chat_id_str, target_str = query.data.split(":", maxsplit=2)
    chat_id = int(chat_id_str)
    voter_id = update.effective_user.id

    storage = _get_storage(context)
    lang = storage.get_chat_language(chat_id) or "en"
    games = context.bot_data.setdefault("games", {})
    game = games.get(chat_id)
    if game is None or game.get("phase") != "day":
        await query.answer()
        return

    if voter_id not in game.get("alive", set()):
        await query.answer(
            get_text("game_vote_alive_only", lang), show_alert=True
        )
        return

    target_id = None if target_str == "skip" else int(target_str)
    game["votes"][voter_id] = target_id
    await query.answer(get_text("game_vote_recorded", lang))

    if len(game["votes"]) >= len(game["alive"]):
        await _resolve_day(context, chat_id)


async def stopgame_command(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Stop an active game in the group and unmute all muted players."""
    if update.message is None or update.effective_chat is None:
        return
    chat_id = update.effective_chat.id
    storage = _get_storage(context)
    lang = storage.get_chat_language(chat_id) or "en"
    games = context.bot_data.setdefault("games", {})
    game = games.pop(chat_id, None)
    if game is None:
        await update.message.reply_text(get_text("game_no_active", lang))
        return

    _cancel_timer(game)
    await _unmute_players(context.bot, chat_id, game.get("muted", set()))
    await _unpin_and_delete_lobby(
        context.bot, chat_id, game.get("lobby_msg_id")
    )
    await update.message.reply_text(get_text("game_stopped", lang))
    await _kick_players_from_group(
        context.bot, chat_id, list(game.get("players", {}).keys())
    )
