from __future__ import annotations

from typing import Optional

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo

from locales import (
    DANGEROUS_ROLES,
    DEFAULT_LANGUAGE,
    ROLES_ORDER,
    SHOP_ITEMS,
    SUPPORTED_LANGUAGES,
    get_role_info,
    get_text,
)


def build_language_keyboard(prefix: str = "lang") -> InlineKeyboardMarkup:
    """Build the 3-language selection keyboard (RU, EN, UZ)."""
    ru = SUPPORTED_LANGUAGES["ru"]
    en = SUPPORTED_LANGUAGES["en"]
    uz = SUPPORTED_LANGUAGES["uz"]

    keyboard = [
        [
            InlineKeyboardButton(
                f"{ru['flag']} {ru['name']}",
                callback_data=f"{prefix}:ru",
            ),
            InlineKeyboardButton(
                f"{en['flag']} {en['name']}",
                callback_data=f"{prefix}:en",
            ),
        ],
        [
            InlineKeyboardButton(
                f"{uz['flag']} {uz['name']}",
                callback_data=f"{prefix}:uz",
            ),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def build_main_menu_keyboard(
    lang: str,
    bot_username: Optional[str] = None,
    game_chat_url: Optional[str] = None,
) -> InlineKeyboardMarkup:
    """Build the main host-bot menu matching the reference layout."""
    if bot_username:
        add_btn = InlineKeyboardButton(
            get_text("btn_add_to_chat", lang),
            url=f"https://t.me/{bot_username}?startgroup=true",
        )
    else:
        add_btn = InlineKeyboardButton(
            get_text("btn_add_to_chat", lang),
            callback_data="menu:add_to_chat",
        )

    if game_chat_url:
        enter_btn = InlineKeyboardButton(
            get_text("btn_enter_chat", lang),
            url=game_chat_url,
        )
    else:
        enter_btn = InlineKeyboardButton(
            get_text("btn_enter_chat", lang),
            callback_data="menu:enter_chat",
        )

    keyboard = [
        [add_btn],
        [enter_btn],
        [
            InlineKeyboardButton(
                get_text("btn_language", lang),
                callback_data="menu:language",
            )
        ],
        [
            InlineKeyboardButton(
                get_text("btn_shop", lang),
                callback_data="menu:shop",
                style="primary",
            ),
        ],
        [
            InlineKeyboardButton(
                get_text("btn_profile", lang),
                callback_data="menu:profile",
            ),
            InlineKeyboardButton(
                get_text("btn_roles", lang),
                callback_data="menu:roles",
            ),
        ],
        [
            InlineKeyboardButton(
                get_text("btn_rules", lang),
                callback_data="menu:rules",
            ),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def build_back_keyboard(lang: str, target: str = "menu:main") -> InlineKeyboardMarkup:
    """Build a single Back button to return to the target menu."""
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton(get_text("btn_back", lang), callback_data=target)]]
    )


def build_roles_keyboard(lang: str) -> InlineKeyboardMarkup:
    """Build the 2-column list of 16 roles with danger/innocent button styles."""
    rows = []
    for idx in range(0, len(ROLES_ORDER), 2):
        row = []
        for role_key in ROLES_ORDER[idx : idx + 2]:
            info = get_role_info(role_key, lang)
            label = info["label"] if info else role_key
            btn_style = "danger" if role_key in DANGEROUS_ROLES else "primary"
            row.append(
                InlineKeyboardButton(
                    label,
                    callback_data=f"role:{role_key}",
                    style=btn_style,
                )
            )
        rows.append(row)
    rows.append(
        [InlineKeyboardButton(get_text("btn_back", lang), callback_data="menu:main")]
    )
    return InlineKeyboardMarkup(rows)


def build_shop_keyboard(lang: str) -> InlineKeyboardMarkup:
    """Build 2-column shop items keyboard plus Back button."""
    rows = []
    for idx in range(0, len(SHOP_ITEMS), 2):
        row = []
        for item_key, price, names in SHOP_ITEMS[idx : idx + 2]:
            name = names.get(lang) or names[DEFAULT_LANGUAGE]
            row.append(
                InlineKeyboardButton(
                    f"{name} ({price}💵)",
                    callback_data=f"buy:{item_key}",
                )
            )
        rows.append(row)
    rows.append(
        [
            InlineKeyboardButton(
                get_text("shop_btn_exchange_gem", lang),
                callback_data="gem:exchange",
                style="primary",
            ),
            InlineKeyboardButton(
                get_text("shop_btn_buy_role", lang),
                callback_data="menu:buy_role",
                style="primary",
            ),
        ]
    )
    rows.append(
        [InlineKeyboardButton(get_text("btn_back", lang), callback_data="menu:main")]
    )
    return InlineKeyboardMarkup(rows)


def build_buy_role_keyboard(lang: str) -> InlineKeyboardMarkup:
    """Build keyboard for reserving a role for the next game with 1 Olmos."""
    role_keys = ("don", "detective", "doctor", "maniac")
    rows = []
    for idx in range(0, len(role_keys), 2):
        row = []
        for rk in role_keys[idx : idx + 2]:
            info = get_role_info(rk, lang)
            label = info["label"] if info else rk
            btn_style = "danger" if rk in DANGEROUS_ROLES else "primary"
            row.append(
                InlineKeyboardButton(
                    label,
                    callback_data=f"buyrole:{rk}",
                    style=btn_style,
                )
            )
        rows.append(row)
    rows.append(
        [InlineKeyboardButton(get_text("btn_back", lang), callback_data="menu:shop")]
    )
    return InlineKeyboardMarkup(rows)


def build_game_lobby_keyboard(lang: str) -> InlineKeyboardMarkup:
    """Build group lobby keyboard with only the Join button."""
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    get_text("game_btn_join", lang),
                    callback_data="game:join",
                    style="primary",
                ),
            ],
        ]
    )


def build_go_to_group_keyboard(
    lang: str,
    group_url: str = "",
    chat_id: int = 0,
    joined: bool = True,
    webapp_url: str = "",
) -> InlineKeyboardMarkup:
    """Build private Go to game (Mini App) + Leave (or Rejoin) buttons."""
    if not joined:
        return InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        get_text("game_btn_join", lang),
                        callback_data=f"rejoin:{chat_id}",
                        style="primary",
                    )
                ]
            ]
        )

    rows = []
    if webapp_url:
        full_url = f"{webapp_url.rstrip('/')}/?chat_id={chat_id}"
        if full_url.startswith("https://"):
            rows.append(
                [
                    InlineKeyboardButton(
                        get_text("game_btn_go_to_group", lang),
                        web_app=WebAppInfo(url=full_url),
                        style="primary",
                    )
                ]
            )
        else:
            rows.append(
                [
                    InlineKeyboardButton(
                        get_text("game_btn_go_to_group", lang),
                        url=full_url,
                        style="primary",
                    )
                ]
            )
    elif group_url:
        rows.append(
            [
                InlineKeyboardButton(
                    get_text("game_btn_go_to_group", lang),
                    url=group_url,
                    style="primary",
                )
            ]
        )
    else:
        rows.append(
            [
                InlineKeyboardButton(
                    get_text("game_btn_go_to_group", lang),
                    callback_data=f"gotogroup:{chat_id}",
                    style="primary",
                )
            ]
        )
    rows.append(
        [
            InlineKeyboardButton(
                get_text("game_btn_leave", lang),
                callback_data=f"leave:{chat_id}",
                style="danger",
            )
        ]
    )
    return InlineKeyboardMarkup(rows)


def build_open_miniapp_keyboard(
    lang: str, webapp_url: str, chat_id: int
) -> Optional[InlineKeyboardMarkup]:
    """Build button to open the Mafia Mini App for this game."""
    if not webapp_url:
        return None
    full_url = f"{webapp_url.rstrip('/')}/?chat_id={chat_id}"
    if full_url.startswith("https://"):
        btn = InlineKeyboardButton(
            get_text("game_btn_open_miniapp", lang),
            web_app=WebAppInfo(url=full_url),
            style="primary",
        )
    else:
        btn = InlineKeyboardButton(
            get_text("game_btn_open_miniapp", lang),
            url=full_url,
            style="primary",
        )
    return InlineKeyboardMarkup([[btn]])


def build_host_control_keyboard(lang: str, chat_id: int) -> InlineKeyboardMarkup:
    """Build private Start / Cancel / +Test bot controls sent only to the room creator."""
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    get_text("game_btn_start", lang),
                    callback_data=f"host:start:{chat_id}",
                ),
                InlineKeyboardButton(
                    get_text("game_btn_cancel", lang),
                    callback_data=f"host:cancel:{chat_id}",
                ),
            ],
            [
                InlineKeyboardButton(
                    get_text("game_btn_add_bot", lang),
                    callback_data=f"host:addbot:{chat_id}",
                    style="primary",
                ),
            ],
        ]
    )


def build_night_action_keyboard(
    action: str,
    chat_id: int,
    targets: list[tuple[int, str]],
) -> InlineKeyboardMarkup:
    """Build target selection buttons for night actions (kill/heal)."""
    rows = [
        [
            InlineKeyboardButton(
                name,
                callback_data=f"night:{action}:{chat_id}:{target_id}",
            )
        ]
        for target_id, name in targets
    ]
    return InlineKeyboardMarkup(rows)


def build_group_night_keyboard(
    chat_id: int,
    targets: list[tuple[int, str]],
) -> InlineKeyboardMarkup:
    """Build in-group night target buttons (role-checked privately per click)."""
    rows = [
        [
            InlineKeyboardButton(
                name,
                callback_data=f"night_group:{chat_id}:{target_id}",
            )
        ]
        for target_id, name in targets
    ]
    return InlineKeyboardMarkup(rows)


def build_vote_keyboard(
    chat_id: int,
    lang: str,
    targets: list[tuple[int, str]],
) -> InlineKeyboardMarkup:
    """Build day voting buttons for alive players plus Skip."""
    rows = [
        [
            InlineKeyboardButton(
                name,
                callback_data=f"vote:{chat_id}:{target_id}",
            )
        ]
        for target_id, name in targets
    ]
    rows.append(
        [
            InlineKeyboardButton(
                get_text("game_vote_skip", lang),
                callback_data=f"vote:{chat_id}:skip",
            )
        ]
    )
    return InlineKeyboardMarkup(rows)
