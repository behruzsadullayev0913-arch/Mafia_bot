from __future__ import annotations

import hashlib
import hmac
import json
from pathlib import Path
from typing import Any, Callable, Dict, Optional
from urllib.parse import parse_qsl

from aiohttp import web

from locales import get_role_info, get_text

WEBAPP_HTML_PATH = Path(__file__).parent / "webapp" / "index.html"


def verify_telegram_init_data(
    init_data: str, bot_token: str
) -> Optional[int]:
    """Verify Telegram WebApp initData HMAC signature and return user_id."""
    if not init_data or not bot_token:
        return None
    parsed = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = parsed.pop("hash", None)
    if not received_hash:
        return None

    data_check_string = "\n".join(
        f"{k}={v}" for k, v in sorted(parsed.items())
    )
    secret_key = hmac.new(
        b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256
    ).digest()
    computed_hash = hmac.new(
        secret_key, data_check_string.encode("utf-8"), hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(computed_hash, received_hash):
        return None

    user_raw = parsed.get("user")
    if not user_raw:
        return None
    try:
        user_obj = json.loads(user_raw)
        return int(user_obj["id"])
    except (ValueError, KeyError, TypeError):
        return None


def _resolve_user_id(
    request: web.Request, body: Optional[Dict[str, Any]] = None
) -> Optional[int]:
    bot_token: str = request.app["bot_token"]
    init_data = request.headers.get("X-Telegram-Init-Data", "")
    if not init_data and body:
        init_data = str(body.get("initData", "") or "")
    if init_data:
        verified = verify_telegram_init_data(init_data, bot_token)
        if verified is not None:
            return verified

    raw_uid = request.query.get("user_id")
    if not raw_uid and body:
        raw_uid = body.get("user_id")
    if raw_uid is not None:
        try:
            return int(raw_uid)
        except (ValueError, TypeError):
            return None
    return None


def _resolve_chat_id(
    request: web.Request,
    games: Dict[int, Dict[str, Any]],
    user_id: Optional[int],
    body: Optional[Dict[str, Any]] = None,
) -> Optional[int]:
    raw_cid = request.query.get("chat_id")
    if not raw_cid and body:
        raw_cid = body.get("chat_id")
    if raw_cid is not None:
        try:
            return int(raw_cid)
        except (ValueError, TypeError):
            pass
    if user_id is not None:
        for cid, g in games.items():
            if user_id in g.get("players", {}):
                return cid
    if games:
        return next(iter(games.keys()))
    return None


def create_webapp(
    application,
    bot_token: str,
    resolve_night_cb: Callable,
    resolve_day_cb: Callable,
    night_action_for_role_cb: Callable,
    start_game_cb: Optional[Callable] = None,
) -> web.Application:
    """Create the aiohttp WebApp serving the Mafia Mini App UI and JSON API."""
    app = web.Application()
    app["bot_app"] = application
    app["bot_token"] = bot_token

    async def index_handler(_request: web.Request) -> web.Response:
        html_content = WEBAPP_HTML_PATH.read_text(encoding="utf-8")
        return web.Response(text=html_content, content_type="text/html")

    async def health_handler(_request: web.Request) -> web.Response:
        return web.json_response({"ok": True})

    async def state_handler(request: web.Request) -> web.Response:
        games: Dict[int, Dict[str, Any]] = application.bot_data.setdefault(
            "games", {}
        )
        storage = application.bot_data["storage"]
        uid = _resolve_user_id(request)
        cid = _resolve_chat_id(request, games, uid)

        if cid is None or cid not in games:
            return web.json_response(
                {
                    "active": False,
                    "phase": "none",
                    "messages": [],
                    "players": [],
                    "private_notes": [],
                }
            )

        game = games[cid]
        players: Dict[int, str] = game.get("players", {})
        alive: set[int] = game.get("alive", set(players.keys()))
        roles: Dict[int, str] = game.get("roles", {})
        phase = game.get("phase", "lobby")
        lang = (
            storage.get_language(uid)
            if uid is not None
            else (storage.get_chat_language(cid) or "uz")
        )

        role_info = None
        if uid is not None and uid in roles:
            r_data = get_role_info(roles[uid], lang)
            if r_data:
                role_info = {
                    "key": roles[uid],
                    "label": r_data["label"],
                    "desc": r_data["desc"],
                }

        is_player = uid in players if uid is not None else False
        is_alive = uid in alive if uid is not None else False
        night_action = (
            night_action_for_role_cb(roles.get(uid, "townie"), roles, alive)
            if uid is not None and phase == "night" and is_alive
            else ""
        )

        player_list = [
            {
                "id": pid,
                "name": name,
                "alive": pid in alive,
                "is_me": pid == uid,
            }
            for pid, name in players.items()
        ]
        private_notes = game.get("private_notes", {}).get(uid, []) if uid else []

        return web.json_response(
            {
                "active": True,
                "chat_id": cid,
                "phase": phase,
                "is_player": is_player,
                "is_host": uid == game.get("host_id") if uid is not None else False,
                "is_alive": is_alive,
                "role": role_info,
                "night_action": night_action,
                "night_acted": uid in game.get("night_acted", set())
                if uid
                else False,
                "voted": uid in game.get("votes", {}) if uid else False,
                "players": player_list,
                "messages": game.get("chat_messages", [])[-60:],
                "private_notes": private_notes[-10:],
            }
        )

    async def chat_handler(request: web.Request) -> web.Response:
        try:
            body = await request.json()
        except Exception:
            return web.json_response({"error": "Invalid JSON"}, status=400)

        games: Dict[int, Dict[str, Any]] = application.bot_data.setdefault(
            "games", {}
        )
        uid = _resolve_user_id(request, body)
        cid = _resolve_chat_id(request, games, uid, body)
        if uid is None or cid is None or cid not in games:
            return web.json_response({"error": "Game not found"}, status=404)

        game = games[cid]
        if uid not in game.get("alive", set()):
            return web.json_response(
                {"error": "Eliminated players cannot chat"}, status=403
            )

        text = str(body.get("text", "")).strip()
        if not text:
            return web.json_response({"error": "Empty message"}, status=400)

        sender = game["players"].get(uid, "Player")
        game.setdefault("chat_messages", []).append(
            {"sender": sender, "text": text[:300], "system": False}
        )
        return web.json_response({"ok": True})

    async def night_handler(request: web.Request) -> web.Response:
        try:
            body = await request.json()
        except Exception:
            return web.json_response({"error": "Invalid JSON"}, status=400)

        games: Dict[int, Dict[str, Any]] = application.bot_data.setdefault(
            "games", {}
        )
        uid = _resolve_user_id(request, body)
        cid = _resolve_chat_id(request, games, uid, body)
        if uid is None or cid is None or cid not in games:
            return web.json_response({"error": "Game not found"}, status=404)

        game = games[cid]
        if game.get("phase") != "night" or uid not in game.get("alive", set()):
            return web.json_response({"error": "Not allowed"}, status=403)

        try:
            target_id = int(body.get("target_id"))
        except (TypeError, ValueError):
            return web.json_response({"error": "Invalid target"}, status=400)

        roles = game.get("roles", {})
        alive = game.get("alive", set())
        action = night_action_for_role_cb(roles.get(uid, "townie"), roles, alive)
        if not action:
            return web.json_response({"error": "Your role sleeps"}, status=403)

        game.setdefault("night_actions", {})[uid] = (action, target_id)
        game.setdefault("night_acted", set()).add(uid)
        if game.get("expected_night_actors", set()).issubset(
            game["night_acted"]
        ):
            await resolve_night_cb(application, cid)

        return web.json_response({"ok": True})

    async def vote_handler(request: web.Request) -> web.Response:
        try:
            body = await request.json()
        except Exception:
            return web.json_response({"error": "Invalid JSON"}, status=400)

        games: Dict[int, Dict[str, Any]] = application.bot_data.setdefault(
            "games", {}
        )
        uid = _resolve_user_id(request, body)
        cid = _resolve_chat_id(request, games, uid, body)
        if uid is None or cid is None or cid not in games:
            return web.json_response({"error": "Game not found"}, status=404)

        game = games[cid]
        if game.get("phase") != "day" or uid not in game.get("alive", set()):
            return web.json_response({"error": "Not allowed"}, status=403)

        raw_target = body.get("target_id")
        target_id: Optional[int] = None
        if raw_target not in (None, "skip", ""):
            try:
                target_id = int(raw_target)
            except (TypeError, ValueError):
                return web.json_response({"error": "Invalid target"}, status=400)

        game.setdefault("votes", {})[uid] = target_id
        if len(game["votes"]) >= len(game.get("alive", set())):
            await resolve_day_cb(application, cid)

        return web.json_response({"ok": True})

    async def host_handler(request: web.Request) -> web.Response:
        try:
            body = await request.json()
        except Exception:
            return web.json_response({"error": "Invalid JSON"}, status=400)

        games: Dict[int, Dict[str, Any]] = application.bot_data.setdefault(
            "games", {}
        )
        uid = _resolve_user_id(request, body)
        cid = _resolve_chat_id(request, games, uid, body)
        if uid is None or cid is None or cid not in games:
            return web.json_response({"error": "Game not found"}, status=404)

        game = games[cid]
        if uid != game.get("host_id"):
            return web.json_response({"error": "Host only"}, status=403)

        action = str(body.get("action", ""))
        if action == "addbot":
            if game.get("phase") in ("night", "day"):
                return web.json_response({"error": "Already started"}, status=400)
            players = game["players"]
            bot_num = sum(1 for pid in players if pid < 0) + 1
            players[-10000 - bot_num] = f"🤖 Bot-{bot_num}"
            return web.json_response({"ok": True})

        if action == "cancel":
            games.pop(cid, None)
            return web.json_response({"ok": True})

        if action == "start":
            if len(game.get("players", {})) < 4:
                return web.json_response(
                    {"error": "Kamida 4 ta o'yinchi kerak"}, status=400
                )
            if start_game_cb is not None:
                await start_game_cb(application, cid)
            return web.json_response({"ok": True})

        return web.json_response({"error": "Unknown action"}, status=400)

    app.router.add_get("/", index_handler)
    app.router.add_get("/health", health_handler)
    app.router.add_get("/api/state", state_handler)
    app.router.add_post("/api/chat", chat_handler)
    app.router.add_post("/api/night", night_handler)
    app.router.add_post("/api/vote", vote_handler)
    app.router.add_post("/api/host", host_handler)
    return app
