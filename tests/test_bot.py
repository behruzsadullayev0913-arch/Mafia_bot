from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import AsyncMock

from handlers import (
    _eliminate_player,
    _finish_game,
    _resolve_day,
    _resolve_night,
    check_winner,
    game_callback,
    game_command,
    host_control_callback,
    night_group_callback,
    removehost_command,
    start_command,
)

from keyboards import (
    build_game_lobby_keyboard,
    build_go_to_group_keyboard,
    build_host_control_keyboard,
    build_language_keyboard,
    build_main_menu_keyboard,
    build_roles_keyboard,
)
from locales import SUPPORTED_LANGUAGES, get_language_label, get_role_info, get_text
from storage import UserStorage


class MafiaBotMenuTests(unittest.TestCase):
    def test_only_three_languages_exist(self) -> None:
        self.assertEqual(set(SUPPORTED_LANGUAGES.keys()), {"ru", "en", "uz"})

    def test_language_keyboard_layout(self) -> None:
        markup = build_language_keyboard()
        buttons = [btn.text for row in markup.inline_keyboard for btn in row]
        self.assertEqual(
            buttons,
            ["🇷🇺 Русский", "🇺🇸 English", "🇺🇿 O'zbek"],
        )
        callbacks = [btn.callback_data for row in markup.inline_keyboard for btn in row]
        self.assertEqual(callbacks, ["lang:ru", "lang:en", "lang:uz"])

    def test_main_menu_keyboard_layout(self) -> None:
        markup = build_main_menu_keyboard(
            lang="en",
            bot_username="test_mafia_bot",
            game_chat_url="https://t.me/test_mafia_chat",
        )
        rows = markup.inline_keyboard
        self.assertEqual(len(rows), 6)
        self.assertEqual(rows[0][0].text, "🤵🏻 Add the game to your chat")
        self.assertEqual(
            rows[0][0].url, "https://t.me/test_mafia_bot?startgroup=true"
        )
        self.assertEqual(rows[1][0].text, "🎲 Enter the chat")
        self.assertEqual(rows[1][0].url, "https://t.me/test_mafia_chat")
        self.assertEqual(rows[2][0].text, "🇺🇸 Language / Language")
        self.assertEqual(rows[2][0].callback_data, "menu:language")
        self.assertEqual(rows[3][0].text, "🛒 Shop")
        self.assertEqual(rows[3][0].style, "primary")
        self.assertEqual(
            [btn.text for btn in rows[4]],
            ["👤 Profile", "🎭 Roles"],
        )
        self.assertEqual(rows[5][0].text, "📜 Game rules")
        self.assertEqual(rows[5][0].callback_data, "menu:rules")

    def test_storage_language_persistence(self) -> None:
        with TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "test.db"
            storage = UserStorage(db_path=db_path)
            self.assertEqual(storage.get_language(12345), "en")
            storage.set_language(12345, "uz")
            self.assertEqual(storage.get_language(12345), "uz")
            storage.set_language(12345, "ru")
            self.assertEqual(storage.get_language(12345), "ru")

    def test_localized_texts_and_labels(self) -> None:
        self.assertEqual(get_language_label("uz"), "🇺🇿 O'zbek")
        self.assertIn("Mafia", get_text("main_menu", "uz"))
        self.assertIn("Мафию", get_text("main_menu", "ru"))
        self.assertIn("Mafia", get_text("main_menu", "en"))

    def test_upsert_full_profile_and_render(self) -> None:
        with TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "test_profile.db"
            storage = UserStorage(db_path=db_path)
            profile = storage.upsert_profile(
                8709748026,
                full_name="Санжар",
                language="uz",
                dollar=195,
                almex_coin=0,
                olmos=1,
                games_played=1,
                wins=0,
            )
            self.assertEqual(profile.full_name, "Санжар")
            self.assertEqual(profile.dollar, 195)
            self.assertEqual(profile.olmos, 1)
            self.assertEqual(profile.games_played, 1)

            rendered = get_text("profile_text", "uz").format(
                user_id=profile.user_id,
                full_name=profile.full_name,
                dollar=profile.dollar,
                almex_coin=profile.almex_coin,
                olmos=profile.olmos,
                himoya=profile.himoya,
                qotildan_himoya=profile.qotildan_himoya,
                ovoz_himoya=profile.ovoz_himoya,
                miltiq=profile.miltiq,
                maska=profile.maska,
                soxta_hujjat=profile.soxta_hujjat,
                verbena_giyohi=profile.verbena_giyohi,
                temir_qalqon=profile.temir_qalqon,
                next_role=profile.next_role,
                games_played=profile.games_played,
                wins=profile.wins,
            )
            self.assertIn("8709748026", rendered)
            self.assertIn("Санжар", rendered)
            self.assertIn("195", rendered)

    def test_roles_keyboard_has_16_roles_and_back(self) -> None:
        markup = build_roles_keyboard("en")
        rows = markup.inline_keyboard
        self.assertEqual(len(rows), 9)
        role_buttons = [btn.text for row in rows[:8] for btn in row]
        self.assertEqual(
            role_buttons,
            [
                "👨🏼 Townie",
                "🤵🏻 Don",
                "🤵🏼 Mafia",
                "🕵🏻‍♂️ Detective",
                "👮🏻‍♂️ Sergeant",
                "👨🏻‍⚕️ Doctor",
                "🔪 Maniac",
                "💃🏻 Hooker",
                "👨🏼‍💼 Lawyer",
                "🤦🏼‍♂️ Suicide",
                "🧙🏻‍♂️ Hobo",
                "🤞🏻 Lucky",
                "💣 Kamikaze",
                "📰 Journalist",
                "🛡 Bodyguard",
                "🏛 Mayor",
            ],
        )
        self.assertEqual(rows[8][0].text, "🔙 Back")
        self.assertEqual(rows[8][0].callback_data, "menu:main")
        self.assertIsNotNone(get_role_info("mayor", "uz"))
        # Dangerous roles are red (danger), innocent roles are blue (primary)
        self.assertEqual(rows[0][0].style, "primary")  # Townie
        self.assertEqual(rows[0][1].style, "danger")   # Don
        self.assertEqual(rows[3][0].style, "danger")   # Maniac
        self.assertEqual(rows[2][1].style, "primary")  # Doctor

    def test_shop_buy_item(self) -> None:
        with TemporaryDirectory() as tmp:
            storage = UserStorage(db_path=Path(tmp) / "test_shop.db")
            storage.upsert_profile(111, dollar=120)
            self.assertTrue(storage.buy_shop_item(111, "himoya", 50))
            self.assertFalse(storage.buy_shop_item(111, "qotildan_himoya", 100))
            user = storage.get_user(111)
            self.assertEqual(user.dollar, 70)
            self.assertEqual(user.himoya, 1)

    def test_olmos_exchange_and_next_role(self) -> None:
        with TemporaryDirectory() as tmp:
            storage = UserStorage(db_path=Path(tmp) / "test_olmos.db")
            storage.upsert_profile(222, olmos=2, dollar=10)
            self.assertTrue(storage.exchange_olmos_for_dollars(222))
            self.assertTrue(storage.buy_next_role_with_olmos(222, "don"))
            self.assertFalse(storage.exchange_olmos_for_dollars(222))

            user = storage.get_user(222)
            self.assertEqual(user.olmos, 0)
            self.assertEqual(user.dollar, 210)
            self.assertEqual(user.next_role, "don")
            self.assertEqual(storage.consume_next_role(222), "don")
            self.assertEqual(storage.consume_next_role(222), "")

    def test_username_preset_and_admin_assignment(self) -> None:
        with TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "test_preset.db"
            storage = UserStorage(db_path=db_path)
            storage.set_username_preset(
                "@Bekmurodvich",
                language="uz",
                is_admin=True,
                dollar=195,
                olmos=1,
                games_played=1,
            )
            profile = storage.get_or_create_user(
                999001,
                full_name="Bekmurodvich",
                username="Bekmurodvich",
            )
            self.assertTrue(profile.is_admin)
            self.assertEqual(profile.language, "uz")
            self.assertEqual(profile.dollar, 195)
            self.assertEqual(profile.olmos, 1)
            self.assertEqual(profile.games_played, 1)

    def test_chat_language_and_game_lobby_keyboard(self) -> None:
        with TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "test_chat.db"
            storage = UserStorage(db_path=db_path)
            self.assertIsNone(storage.get_chat_language(-10012345))
            storage.set_chat_language(-10012345, "uz")
            self.assertEqual(storage.get_chat_language(-10012345), "uz")

        chat_lang_kb = build_language_keyboard(prefix="chatlang")
        callbacks = [
            btn.callback_data
            for row in chat_lang_kb.inline_keyboard
            for btn in row
        ]
        self.assertEqual(callbacks, ["chatlang:ru", "chatlang:en", "chatlang:uz"])

        lobby_kb = build_game_lobby_keyboard("uz")
        lobby_callbacks = [
            btn.callback_data for row in lobby_kb.inline_keyboard for btn in row
        ]
        self.assertEqual(lobby_callbacks, ["game:join"])
        self.assertEqual(lobby_kb.inline_keyboard[0][0].style, "primary")

        host_kb = build_host_control_keyboard("uz", -10012345)
        host_callbacks = [
            btn.callback_data for row in host_kb.inline_keyboard for btn in row
        ]
        self.assertEqual(
            host_callbacks,
            [
                "host:start:-10012345",
                "host:cancel:-10012345",
                "host:addbot:-10012345",
            ],
        )


class MafiaMuteAndWinnerTests(unittest.IsolatedAsyncioTestCase):
    def test_check_winner(self) -> None:
        roles = {1: "don", 2: "detective", 3: "doctor", 4: "townie"}
        self.assertIsNone(check_winner(roles, {1, 2, 3, 4}))
        self.assertEqual(check_winner(roles, {2, 3, 4}), "town")
        self.assertEqual(check_winner(roles, {1, 2}), "mafia")

    async def test_eliminated_player_unpins_on_finish(self) -> None:
        with TemporaryDirectory() as tmp:
            storage = UserStorage(db_path=Path(tmp) / "disc_test.db")
            storage.set_chat_language(-100999, "uz")
            send_mock = AsyncMock()
            unpin_mock = AsyncMock()
            delete_mock = AsyncMock()
            restrict_mock = AsyncMock()
            bot = SimpleNamespace(
                send_message=send_mock,
                unpin_chat_message=unpin_mock,
                delete_message=delete_mock,
                restrict_chat_member=restrict_mock,
            )
            game = {
                "players": {1: "Don", 2: "Det", 3: "Doc", 4: "Town"},
                "roles": {1: "don", 2: "detective", 3: "doctor", 4: "townie"},
                "alive": {1, 2, 3, 4},
                "eliminated": set(),
                "lobby_msg_id": 777,
                "phase": "day",
                "timer_task": None,
            }
            context = SimpleNamespace(
                bot=bot,
                bot_data={"storage": storage, "games": {-100999: game}},
            )

            await _eliminate_player(context, -100999, game, 4)
            self.assertNotIn(4, game["alive"])
            self.assertIn(4, game["eliminated"])

            await _finish_game(context, -100999, "town")
            unpin_mock.assert_called_once_with(chat_id=-100999, message_id=777)
            delete_mock.assert_called_once_with(chat_id=-100999, message_id=777)
            self.assertEqual(storage.get_user(2).wins, 1)
            self.assertEqual(storage.get_user(2).dollar, 100)
            self.assertEqual(storage.get_user(1).wins, 0)
            self.assertEqual(storage.get_user(1).dollar, 25)
            self.assertEqual(storage.get_user(4).games_played, 1)

    async def test_start_asks_language_only_once(self) -> None:
        with TemporaryDirectory() as tmp:
            storage = UserStorage(db_path=Path(tmp) / "test_start.db")
            reply_mock = AsyncMock()
            update = SimpleNamespace(
                message=SimpleNamespace(reply_text=reply_mock),
                effective_user=SimpleNamespace(
                    id=555001, full_name="Ali", username="ali"
                ),
                effective_chat=SimpleNamespace(id=555001, type="private"),
            )
            context = SimpleNamespace(
                bot=SimpleNamespace(
                    username="mafia_test_bot", send_sticker=AsyncMock()
                ),
                bot_data={"storage": storage},
                args=[],
            )

            await start_command(update, context)
            first_text = reply_mock.call_args_list[0].kwargs["text"]
            self.assertIn("Choose your language", first_text)

            storage.set_language(555001, "uz")
            await start_command(update, context)
            second_text = reply_mock.call_args_list[1].kwargs["text"]
            self.assertIn("Salom!", second_text)

    async def test_item_protection_and_suicide_win_and_admin_currency(self) -> None:
        with TemporaryDirectory() as tmp:
            storage = UserStorage(db_path=Path(tmp) / "test_full.db")
            storage.set_chat_language(-100777, "uz")
            storage.upsert_profile(1, is_admin=True, dollar=0, olmos=0)
            storage.upsert_profile(2, himoya=1)
            storage.upsert_profile(3, ovoz_himoya=1)

            bot = SimpleNamespace(
                restrict_chat_member=AsyncMock(),
                send_message=AsyncMock(),
            )
            game = {
                "players": {1: "Don", 2: "Town", 3: "Mayor", 4: "Suicide"},
                "roles": {1: "don", 2: "townie", 3: "mayor", 4: "suicide"},
                "alive": {1, 2, 3, 4},
                "muted": set(),
                "phase": "night",
                "night_actions": {1: ("kill", 2)},
                "votes": {},
                "timer_task": None,
            }
            context = SimpleNamespace(
                bot=bot,
                bot_data={"storage": storage, "games": {-100777: game}},
                args=["2", "50"],
            )

            # Himoya item saves player 2 at night
            await _resolve_night(context, -100777)
            self.assertIn(2, game["alive"])
            self.assertEqual(storage.get_user(2).himoya, 0)

            # Suicide (4) lynched -> Suicide wins immediately
            game["phase"] = "day"
            game["votes"] = {3: 4, 1: 2}  # Mayor (3) has weight 2 -> 4 gets 2 votes
            await _resolve_day(context, -100777)
            self.assertNotIn(-100777, context.bot_data["games"])
            self.assertEqual(storage.get_user(4).wins, 1)
            self.assertEqual(storage.get_user(2).dollar, 25)

    async def test_only_host_can_start_or_cancel_room(self) -> None:
        with TemporaryDirectory() as tmp:
            storage = UserStorage(db_path=Path(tmp) / "test_host.db")
            storage.set_chat_language(-100555, "uz")
            lobby = {
                "host_id": 100,
                "players": {100: "Host", 101: "P2", 102: "P3", 103: "P4"},
            }
            context = SimpleNamespace(
                bot=SimpleNamespace(send_message=AsyncMock()),
                bot_data={"storage": storage, "games": {-100555: lobby}},
            )

            non_host_answer = AsyncMock()
            non_host_update = SimpleNamespace(
                callback_query=SimpleNamespace(
                    data="game:cancel",
                    answer=non_host_answer,
                    edit_message_text=AsyncMock(),
                ),
                effective_chat=SimpleNamespace(id=-100555),
                effective_user=SimpleNamespace(id=101, full_name="P2"),
            )
            await game_callback(non_host_update, context)
            non_host_answer.assert_called_once()
            self.assertTrue(non_host_answer.call_args.kwargs["show_alert"])
            self.assertIn(-100555, context.bot_data["games"])

            host_update = SimpleNamespace(
                callback_query=SimpleNamespace(
                    data="game:cancel",
                    answer=AsyncMock(),
                    edit_message_text=AsyncMock(),
                ),
                effective_chat=SimpleNamespace(id=-100555),
                effective_user=SimpleNamespace(id=100, full_name="Host"),
            )
            await game_callback(host_update, context)
            self.assertNotIn(-100555, context.bot_data["games"])

    async def test_game_command_requires_host_or_admin(self) -> None:
        with TemporaryDirectory() as tmp:
            storage = UserStorage(db_path=Path(tmp) / "test_perm.db")
            storage.set_chat_language(-100444, "uz")
            reply_mock = AsyncMock()
            context = SimpleNamespace(
                bot=SimpleNamespace(
                    pin_chat_message=AsyncMock(),
                    send_message=AsyncMock(),
                ),
                bot_data={"storage": storage, "games": {}},
            )

            normal_update = SimpleNamespace(
                message=SimpleNamespace(reply_text=reply_mock),
                effective_chat=SimpleNamespace(id=-100444, type="group"),
                effective_user=SimpleNamespace(
                    id=501, full_name="Normal", username="norm"
                ),
            )
            await game_command(normal_update, context)
            self.assertNotIn(-100444, context.bot_data["games"])

            storage.set_host_permission("@norm", True)
            await game_command(normal_update, context)
            self.assertIn(-100444, context.bot_data["games"])

    async def test_reply_removehost_revokes_permission(self) -> None:
        with TemporaryDirectory() as tmp:
            storage = UserStorage(db_path=Path(tmp) / "test_reply_rm.db")
            storage.upsert_profile(1, is_admin=True)
            storage.upsert_profile(777, can_host=True, full_name="HostUser")

            reply_mock = AsyncMock()
            rm_update = SimpleNamespace(
                message=SimpleNamespace(
                    reply_text=reply_mock,
                    reply_to_message=SimpleNamespace(
                        from_user=SimpleNamespace(id=777, full_name="HostUser")
                    ),
                ),
                effective_user=SimpleNamespace(
                    id=1, full_name="Admin", username="admin"
                ),
            )
            context = SimpleNamespace(
                args=[],
                bot_data={"storage": storage},
            )
            await removehost_command(rm_update, context)
            self.assertFalse(storage.get_user(777).can_host)

    async def test_join_sends_go_to_group_button(self) -> None:
        with TemporaryDirectory() as tmp:
            storage = UserStorage(db_path=Path(tmp) / "test_go_group.db")
            storage.set_chat_language(-100333, "uz")
            lobby = {
                "host_id": 100,
                "players": {},
                "lobby_msg_id": 888,
                "group_url": "https://t.me/c/333/888",
            }
            send_mock = AsyncMock()
            edit_mock = AsyncMock()
            context = SimpleNamespace(
                bot=SimpleNamespace(
                    username="mafia_test_bot",
                    send_message=send_mock,
                    edit_message_text=edit_mock,
                ),
                bot_data={"storage": storage, "games": {-100333: lobby}},
            )

            join_update = SimpleNamespace(
                callback_query=SimpleNamespace(
                    data="game:join",
                    answer=AsyncMock(),
                    edit_message_text=AsyncMock(),
                ),
                effective_chat=SimpleNamespace(id=-100333),
                effective_user=SimpleNamespace(id=202, full_name="Player2"),
            )
            await game_callback(join_update, context)
            self.assertIn(202, lobby["players"])
            join_update.callback_query.answer.assert_called_once_with(
                url="https://t.me/mafia_test_bot?start=join_-100333"
            )
            kb = build_go_to_group_keyboard("uz", "https://t.me/c/333/888", -100333)
            self.assertEqual(
                kb.inline_keyboard[0][0].url, "https://t.me/c/333/888"
            )
            self.assertEqual(
                kb.inline_keyboard[1][0].callback_data, "leave:-100333"
            )
            self.assertIsNotNone(build_go_to_group_keyboard("uz", "https://t.me/test"))

    async def test_in_group_night_action_callback(self) -> None:
        with TemporaryDirectory() as tmp:
            storage = UserStorage(db_path=Path(tmp) / "test_ng.db")
            storage.set_chat_language(-100888, "uz")
            game = {
                "players": {1: "Doc", -10001: "🤖 Bot-1", 3: "Don"},
                "roles": {1: "doctor", -10001: "townie", 3: "don"},
                "alive": {1, -10001, 3},
                "phase": "night",
                "night_actions": {},
                "night_acted": set(),
                "expected_night_actors": {1, 3},
                "timer_task": None,
            }
            context = SimpleNamespace(
                bot=SimpleNamespace(send_message=AsyncMock()),
                bot_data={"storage": storage, "games": {-100888: game}},
            )
            doc_answer = AsyncMock()
            doc_update = SimpleNamespace(
                callback_query=SimpleNamespace(
                    data="night_group:-100888:-10001",
                    answer=doc_answer,
                ),
                effective_user=SimpleNamespace(id=1, full_name="Doc"),
            )
            await night_group_callback(doc_update, context)
            self.assertEqual(game["night_actions"][1], ("heal", -10001))
            self.assertTrue(doc_answer.call_args.kwargs["show_alert"])

    async def test_miniapp_chat_and_dead_player_blocked(self) -> None:
        from aiohttp.test_utils import TestClient, TestServer
        from handlers import _resolve_day, _resolve_night, night_action_for_role
        from webapp import create_webapp

        with TemporaryDirectory() as tmp:
            storage = UserStorage(db_path=Path(tmp) / "test_miniapp.db")
            storage.set_chat_language(-100777, "uz")
            game = {
                "players": {1: "Doc", 2: "Don", 3: "Det", 4: "Dead"},
                "roles": {1: "doctor", 2: "don", 3: "detective", 4: "townie"},
                "alive": {1, 2, 3},
                "eliminated": {4},
                "phase": "day",
                "chat_messages": [],
                "private_notes": {},
                "votes": {},
            }
            app_obj = SimpleNamespace(
                bot=SimpleNamespace(send_message=AsyncMock()),
                bot_data={"storage": storage, "games": {-100777: game}},
            )
            web_app = create_webapp(
                app_obj,
                "123:ABC",
                _resolve_night,
                _resolve_day,
                night_action_for_role,
            )
            async with TestClient(TestServer(web_app)) as client:
                res_alive = await client.post(
                    "/api/chat",
                    json={"chat_id": -100777, "user_id": 1, "text": "Salom!"},
                )
                self.assertEqual(res_alive.status, 200)

                res_dead = await client.post(
                    "/api/chat",
                    json={"chat_id": -100777, "user_id": 4, "text": "Men tirikman"},
                )
                self.assertEqual(res_dead.status, 403)

                state_res = await client.get("/api/state?chat_id=-100777&user_id=1")
                self.assertEqual(state_res.status, 200)
                data = await state_res.json()
                self.assertEqual(data["role"]["key"], "doctor")
                self.assertEqual(len(data["messages"]), 1)

    async def test_miniapp_host_can_add_bots_and_start_game(self) -> None:
        from aiohttp.test_utils import TestClient, TestServer
        from handlers import (
            _resolve_day,
            _resolve_night,
            night_action_for_role,
            start_game_from_lobby,
        )
        from webapp import create_webapp

        with TemporaryDirectory() as tmp:
            storage = UserStorage(db_path=Path(tmp) / "test_miniapp_start.db")
            storage.set_chat_language(-100666, "uz")
            lobby = {
                "host_id": 10,
                "players": {10: "Host", 20: "P2"},
                "lobby_msg_id": None,
            }
            app_obj = SimpleNamespace(
                bot=SimpleNamespace(
                    send_message=AsyncMock(),
                    edit_message_text=AsyncMock(),
                ),
                bot_data={"storage": storage, "games": {-100666: lobby}},
            )
            web_app = create_webapp(
                app_obj,
                "123:ABC",
                _resolve_night,
                _resolve_day,
                night_action_for_role,
                start_game_cb=start_game_from_lobby,
            )
            async with TestClient(TestServer(web_app)) as client:
                await client.post(
                    "/api/host",
                    json={"chat_id": -100666, "user_id": 10, "action": "addbot"},
                )
                await client.post(
                    "/api/host",
                    json={"chat_id": -100666, "user_id": 10, "action": "addbot"},
                )
                self.assertEqual(len(lobby["players"]), 4)

                res_start = await client.post(
                    "/api/host",
                    json={"chat_id": -100666, "user_id": 10, "action": "start"},
                )
                self.assertEqual(res_start.status, 200)
                self.assertEqual(lobby["phase"], "night")

    def test_roles_keyboard_has_16_roles_and_back(self) -> None:
        markup = build_roles_keyboard("en")
        rows = markup.inline_keyboard
        self.assertEqual(len(rows), 9)
        role_buttons = [btn.text for row in rows[:8] for btn in row]
        self.assertEqual(
            role_buttons,
            [
                "👨🏼 Townie",
                "🤵🏻 Don",
                "🤵🏼 Mafia",
                "🕵🏻‍♂️ Detective",
                "👮🏻‍♂️ Sergeant",
                "👨🏻‍⚕️ Doctor",
                "🔪 Maniac",
                "💃🏻 Hooker",
                "👨🏼‍💼 Lawyer",
                "🤦🏼‍♂️ Suicide",
                "🧙🏻‍♂️ Hobo",
                "🤞🏻 Lucky",
                "💣 Kamikaze",
                "📰 Journalist",
                "🛡 Bodyguard",
                "🏛 Mayor",
            ],
        )
        self.assertEqual(rows[8][0].text, "🔙 Back")
        self.assertEqual(rows[8][0].callback_data, "menu:main")
        self.assertIsNotNone(get_role_info("mayor", "uz"))
        # Dangerous roles are red (danger), innocent roles are blue (primary)
        self.assertEqual(rows[0][0].style, "primary")  # Townie
        self.assertEqual(rows[0][1].style, "danger")   # Don
        self.assertEqual(rows[3][0].style, "danger")   # Maniac
        self.assertEqual(rows[2][1].style, "primary")  # Doctor

    def test_shop_buy_item(self) -> None:
        with TemporaryDirectory() as tmp:
            storage = UserStorage(db_path=Path(tmp) / "test_shop.db")
            storage.upsert_profile(111, dollar=120)
            self.assertTrue(storage.buy_shop_item(111, "himoya", 50))
            self.assertFalse(storage.buy_shop_item(111, "qotildan_himoya", 100))
            user = storage.get_user(111)
            self.assertEqual(user.dollar, 70)
            self.assertEqual(user.himoya, 1)

    def test_olmos_exchange_and_next_role(self) -> None:
        with TemporaryDirectory() as tmp:
            storage = UserStorage(db_path=Path(tmp) / "test_olmos.db")
            storage.upsert_profile(222, olmos=2, dollar=10)
            self.assertTrue(storage.exchange_olmos_for_dollars(222))
            self.assertTrue(storage.buy_next_role_with_olmos(222, "don"))
            self.assertFalse(storage.exchange_olmos_for_dollars(222))

            user = storage.get_user(222)
            self.assertEqual(user.olmos, 0)
            self.assertEqual(user.dollar, 210)
            self.assertEqual(user.next_role, "don")
            self.assertEqual(storage.consume_next_role(222), "don")
            self.assertEqual(storage.consume_next_role(222), "")


if __name__ == "__main__":
    unittest.main()
