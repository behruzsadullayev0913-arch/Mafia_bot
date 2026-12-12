from __future__ import annotations

import sqlite3
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

from locales import DEFAULT_LANGUAGE, SUPPORTED_LANGUAGES


@dataclass(frozen=True)
class UserProfile:
    user_id: int
    username: str = ""
    full_name: str = ""
    language: str = DEFAULT_LANGUAGE
    is_admin: bool = False
    can_host: bool = False
    dollar: int = 0
    almex_coin: int = 0
    olmos: int = 0
    himoya: int = 0
    qotildan_himoya: int = 0
    ovoz_himoya: int = 0
    miltiq: int = 0
    maska: int = 0
    soxta_hujjat: int = 0
    verbena_giyohi: int = 0
    temir_qalqon: int = 0
    next_role: str = ""
    games_played: int = 0
    wins: int = 0


_EXTRA_COLUMNS: tuple[tuple[str, str], ...] = (
    ("username", "TEXT NOT NULL DEFAULT ''"),
    ("full_name", "TEXT NOT NULL DEFAULT ''"),
    ("is_admin", "INTEGER NOT NULL DEFAULT 0"),
    ("can_host", "INTEGER NOT NULL DEFAULT 0"),
    ("dollar", "INTEGER NOT NULL DEFAULT 0"),
    ("almex_coin", "INTEGER NOT NULL DEFAULT 0"),
    ("olmos", "INTEGER NOT NULL DEFAULT 0"),
    ("himoya", "INTEGER NOT NULL DEFAULT 0"),
    ("qotildan_himoya", "INTEGER NOT NULL DEFAULT 0"),
    ("ovoz_himoya", "INTEGER NOT NULL DEFAULT 0"),
    ("miltiq", "INTEGER NOT NULL DEFAULT 0"),
    ("maska", "INTEGER NOT NULL DEFAULT 0"),
    ("soxta_hujjat", "INTEGER NOT NULL DEFAULT 0"),
    ("verbena_giyohi", "INTEGER NOT NULL DEFAULT 0"),
    ("temir_qalqon", "INTEGER NOT NULL DEFAULT 0"),
    ("next_role", "TEXT NOT NULL DEFAULT ''"),
    ("games_played", "INTEGER NOT NULL DEFAULT 0"),
    ("wins", "INTEGER NOT NULL DEFAULT 0"),
)


class UserStorage:
    """SQLite storage for user language preferences and Mafia profile stats."""

    def __init__(self, db_path: str | Path = "mafia_bot.db") -> None:
        self._db_path = Path(db_path)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with closing(self._connect()) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT NOT NULL DEFAULT '',
                    full_name TEXT NOT NULL DEFAULT '',
                    language TEXT NOT NULL DEFAULT 'en',
                    is_admin INTEGER NOT NULL DEFAULT 0,
                    can_host INTEGER NOT NULL DEFAULT 0,
                    dollar INTEGER NOT NULL DEFAULT 0,
                    almex_coin INTEGER NOT NULL DEFAULT 0,
                    olmos INTEGER NOT NULL DEFAULT 0,
                    himoya INTEGER NOT NULL DEFAULT 0,
                    qotildan_himoya INTEGER NOT NULL DEFAULT 0,
                    ovoz_himoya INTEGER NOT NULL DEFAULT 0,
                    miltiq INTEGER NOT NULL DEFAULT 0,
                    maska INTEGER NOT NULL DEFAULT 0,
                    soxta_hujjat INTEGER NOT NULL DEFAULT 0,
                    verbena_giyohi INTEGER NOT NULL DEFAULT 0,
                    temir_qalqon INTEGER NOT NULL DEFAULT 0,
                    next_role TEXT NOT NULL DEFAULT '',
                    games_played INTEGER NOT NULL DEFAULT 0,
                    wins INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS pending_username_presets (
                    username TEXT PRIMARY KEY,
                    language TEXT NOT NULL DEFAULT 'uz',
                    is_admin INTEGER NOT NULL DEFAULT 0,
                    can_host INTEGER NOT NULL DEFAULT 0,
                    dollar INTEGER NOT NULL DEFAULT 0,
                    almex_coin INTEGER NOT NULL DEFAULT 0,
                    olmos INTEGER NOT NULL DEFAULT 0,
                    himoya INTEGER NOT NULL DEFAULT 0,
                    qotildan_himoya INTEGER NOT NULL DEFAULT 0,
                    ovoz_himoya INTEGER NOT NULL DEFAULT 0,
                    miltiq INTEGER NOT NULL DEFAULT 0,
                    maska INTEGER NOT NULL DEFAULT 0,
                    soxta_hujjat INTEGER NOT NULL DEFAULT 0,
                    verbena_giyohi INTEGER NOT NULL DEFAULT 0,
                    temir_qalqon INTEGER NOT NULL DEFAULT 0,
                    next_role TEXT NOT NULL DEFAULT '',
                    games_played INTEGER NOT NULL DEFAULT 0,
                    wins INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS chats (
                    chat_id INTEGER PRIMARY KEY,
                    language TEXT NOT NULL DEFAULT '',
                    invite_link TEXT NOT NULL DEFAULT ''
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
                """
            )
            existing_cols = {
                row["name"]
                for row in conn.execute("PRAGMA table_info(users)").fetchall()
            }
            for col_name, col_def in _EXTRA_COLUMNS:
                if col_name not in existing_cols:
                    conn.execute(
                        f"ALTER TABLE users ADD COLUMN {col_name} {col_def}"
                    )
            preset_cols = {
                row["name"]
                for row in conn.execute(
                    "PRAGMA table_info(pending_username_presets)"
                ).fetchall()
            }
            if "can_host" not in preset_cols:
                conn.execute(
                    "ALTER TABLE pending_username_presets ADD COLUMN can_host INTEGER NOT NULL DEFAULT 0"
                )
            chat_cols = {
                row["name"]
                for row in conn.execute("PRAGMA table_info(chats)").fetchall()
            }
            if "invite_link" not in chat_cols:
                conn.execute(
                    "ALTER TABLE chats ADD COLUMN invite_link TEXT NOT NULL DEFAULT ''"
                )
            conn.commit()

    @staticmethod
    def _normalize_username(username: Optional[str]) -> str:
        return (username or "").strip().lstrip("@").lower()

    @staticmethod
    def _row_to_profile(row: sqlite3.Row) -> UserProfile:
        return UserProfile(
            user_id=row["user_id"],
            username=row["username"],
            full_name=row["full_name"],
            language=row["language"],
            is_admin=bool(row["is_admin"]),
            can_host=bool(row["can_host"]),
            dollar=row["dollar"],
            almex_coin=row["almex_coin"],
            olmos=row["olmos"],
            himoya=row["himoya"],
            qotildan_himoya=row["qotildan_himoya"],
            ovoz_himoya=row["ovoz_himoya"],
            miltiq=row["miltiq"],
            maska=row["maska"],
            soxta_hujjat=row["soxta_hujjat"],
            verbena_giyohi=row["verbena_giyohi"],
            temir_qalqon=row["temir_qalqon"],
            next_role=row["next_role"],
            games_played=row["games_played"],
            wins=row["wins"],
        )

    def get_user(self, user_id: int) -> Optional[UserProfile]:
        with closing(self._connect()) as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE user_id = ?",
                (user_id,),
            ).fetchone()
        if row is None:
            return None
        return self._row_to_profile(row)

    def get_language(self, user_id: int) -> str:
        user = self.get_user(user_id)
        if user and user.language in SUPPORTED_LANGUAGES:
            return user.language
        return DEFAULT_LANGUAGE

    def set_language(
        self,
        user_id: int,
        language: str,
        full_name: Optional[str] = None,
        username: Optional[str] = None,
    ) -> str:
        if language not in SUPPORTED_LANGUAGES:
            language = DEFAULT_LANGUAGE
        norm_username = self._normalize_username(username)
        with closing(self._connect()) as conn:
            conn.execute(
                """
                INSERT INTO users (user_id, username, full_name, language)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    language = excluded.language,
                    username = CASE
                        WHEN excluded.username != '' THEN excluded.username
                        ELSE users.username
                    END,
                    full_name = CASE
                        WHEN users.full_name = '' THEN excluded.full_name
                        ELSE users.full_name
                    END
                """,
                (user_id, norm_username, full_name or "", language),
            )
            conn.commit()
        if norm_username:
            self._apply_username_preset(user_id, norm_username)
        return language

    def _apply_username_preset(self, user_id: int, norm_username: str) -> None:
        if not norm_username:
            return
        with closing(self._connect()) as conn:
            preset = conn.execute(
                "SELECT * FROM pending_username_presets WHERE username = ?",
                (norm_username,),
            ).fetchone()
            if preset is None:
                return
            conn.execute(
                """
                UPDATE users SET
                    language = ?,
                    is_admin = ?,
                    can_host = ?,
                    dollar = ?,
                    almex_coin = ?,
                    olmos = ?,
                    himoya = ?,
                    qotildan_himoya = ?,
                    ovoz_himoya = ?,
                    miltiq = ?,
                    maska = ?,
                    soxta_hujjat = ?,
                    verbena_giyohi = ?,
                    temir_qalqon = ?,
                    next_role = ?,
                    games_played = ?,
                    wins = ?
                WHERE user_id = ?
                """,
                (
                    preset["language"],
                    preset["is_admin"],
                    preset["can_host"],
                    preset["dollar"],
                    preset["almex_coin"],
                    preset["olmos"],
                    preset["himoya"],
                    preset["qotildan_himoya"],
                    preset["ovoz_himoya"],
                    preset["miltiq"],
                    preset["maska"],
                    preset["soxta_hujjat"],
                    preset["verbena_giyohi"],
                    preset["temir_qalqon"],
                    preset["next_role"],
                    preset["games_played"],
                    preset["wins"],
                    user_id,
                ),
            )
            conn.execute(
                "DELETE FROM pending_username_presets WHERE username = ?",
                (norm_username,),
            )
            conn.commit()

    def get_or_create_user(
        self,
        user_id: int,
        full_name: str = "",
        username: Optional[str] = None,
    ) -> UserProfile:
        norm_username = self._normalize_username(username)
        user = self.get_user(user_id)
        if user is not None:
            updates: dict[str, Any] = {}
            if full_name and not user.full_name:
                updates["full_name"] = full_name
            if norm_username and norm_username != user.username:
                updates["username"] = norm_username
            if updates:
                user = self.upsert_profile(user_id, **updates)
            if norm_username:
                self._apply_username_preset(user_id, norm_username)
                user = self.get_user(user_id) or user
            return user

        self.set_language(
            user_id,
            DEFAULT_LANGUAGE,
            full_name=full_name,
            username=norm_username,
        )
        return self.get_user(user_id) or UserProfile(
            user_id=user_id,
            username=norm_username,
            full_name=full_name,
        )

    def upsert_profile(self, user_id: int, **fields: Any) -> UserProfile:
        """Create or update specific profile fields for any user."""
        allowed = {
            "username",
            "full_name",
            "language",
            "is_admin",
            "can_host",
            "dollar",
            "almex_coin",
            "olmos",
            "himoya",
            "qotildan_himoya",
            "ovoz_himoya",
            "miltiq",
            "maska",
            "soxta_hujjat",
            "verbena_giyohi",
            "temir_qalqon",
            "next_role",
            "games_played",
            "wins",
        }
        updates = {k: v for k, k_val in fields.items() for k, v in [(k, k_val)] if k in allowed}
        if "username" in updates:
            updates["username"] = self._normalize_username(str(updates["username"]))
        if "is_admin" in updates:
            updates["is_admin"] = int(bool(updates["is_admin"]))
        if "can_host" in updates:
            updates["can_host"] = int(bool(updates["can_host"]))
        with closing(self._connect()) as conn:
            conn.execute(
                "INSERT OR IGNORE INTO users (user_id) VALUES (?)",
                (user_id,),
            )
            if updates:
                assignments = ", ".join(f"{col} = ?" for col in updates)
                values = list(updates.values()) + [user_id]
                conn.execute(
                    f"UPDATE users SET {assignments} WHERE user_id = ?",
                    values,
                )
            conn.commit()
        return self.get_user(user_id) or UserProfile(user_id=user_id)

    def set_username_preset(self, username: str, **fields: Any) -> None:
        """Apply profile fields to an existing user by username or queue a preset."""
        norm = self._normalize_username(username)
        if not norm:
            return
        with closing(self._connect()) as conn:
            existing = conn.execute(
                "SELECT user_id FROM users WHERE username = ?",
                (norm,),
            ).fetchone()
        if existing is not None:
            self.upsert_profile(existing["user_id"], **fields)
            return

        allowed = {
            "language",
            "is_admin",
            "can_host",
            "dollar",
            "almex_coin",
            "olmos",
            "himoya",
            "qotildan_himoya",
            "ovoz_himoya",
            "miltiq",
            "maska",
            "soxta_hujjat",
            "verbena_giyohi",
            "temir_qalqon",
            "next_role",
            "games_played",
            "wins",
        }
        updates = {k: v for k, v in fields.items() if k in allowed}
        if "is_admin" in updates:
            updates["is_admin"] = int(bool(updates["is_admin"]))
        if "can_host" in updates:
            updates["can_host"] = int(bool(updates["can_host"]))
        with closing(self._connect()) as conn:
            conn.execute(
                "INSERT OR IGNORE INTO pending_username_presets (username) VALUES (?)",
                (norm,),
            )
            if updates:
                assignments = ", ".join(f"{col} = ?" for col in updates)
                values = list(updates.values()) + [norm]
                conn.execute(
                    f"UPDATE pending_username_presets SET {assignments} WHERE username = ?",
                    values,
                )
            conn.commit()

    def count_users(self) -> int:
        with closing(self._connect()) as conn:
            row = conn.execute("SELECT COUNT(*) AS cnt FROM users").fetchone()
        return int(row["cnt"]) if row else 0

    @staticmethod
    def _normalize_name(name: Optional[str]) -> str:
        return (
            (name or "")
            .strip()
            .lstrip("@")
            .replace("ʻ", "'")
            .replace("’", "'")
            .replace("`", "'")
            .lower()
        )

    def set_host_permission(self, target: str, can_host: bool) -> str:
        """Grant or revoke game-starting permission by user_id, @username, or full_name."""
        cleaned = target.strip()
        if cleaned.lstrip("-").isdigit():
            uid = int(cleaned)
            self.upsert_profile(uid, can_host=can_host)
            return str(uid)
        norm = self._normalize_username(cleaned)
        if not norm:
            return ""
        with closing(self._connect()) as conn:
            row = conn.execute(
                "SELECT user_id FROM users WHERE username = ?",
                (norm,),
            ).fetchone()
            if row is None:
                norm_name = self._normalize_name(cleaned)
                for urow in conn.execute(
                    "SELECT user_id, full_name FROM users"
                ).fetchall():
                    if self._normalize_name(urow["full_name"]) == norm_name:
                        row = urow
                        break
        if row is not None:
            self.upsert_profile(row["user_id"], can_host=can_host)
            return str(row["user_id"])
        self.set_username_preset(norm, can_host=can_host)
        return f"@{norm}"

    def list_hosts(self) -> list[UserProfile]:
        """Return all users who can start games (admins + granted hosts)."""
        with closing(self._connect()) as conn:
            rows = conn.execute(
                "SELECT * FROM users WHERE is_admin = 1 OR can_host = 1 ORDER BY user_id"
            ).fetchall()
        return [self._row_to_profile(r) for r in rows]

    def record_game_result(self, user_id: int, won: bool) -> None:
        """Increment games_played, wins (if won), and award Dollars."""
        reward = 100 if won else 25
        with closing(self._connect()) as conn:
            conn.execute(
                "INSERT OR IGNORE INTO users (user_id) VALUES (?)",
                (user_id,),
            )
            conn.execute(
                """
                UPDATE users
                SET games_played = games_played + 1,
                    wins = wins + ?,
                    dollar = dollar + ?
                WHERE user_id = ?
                """,
                (1 if won else 0, reward, user_id),
            )
            conn.commit()

    def buy_shop_item(self, user_id: int, item_col: str, price: int) -> bool:
        """Atomically deduct dollars and increment an inventory item if affordable."""
        allowed_items = {
            "himoya",
            "qotildan_himoya",
            "ovoz_himoya",
            "miltiq",
            "maska",
            "soxta_hujjat",
            "verbena_giyohi",
            "temir_qalqon",
        }
        if item_col not in allowed_items or price < 0:
            return False
        with closing(self._connect()) as conn:
            cur = conn.execute(
                f"""
                UPDATE users
                SET dollar = dollar - ?,
                    {item_col} = {item_col} + 1
                WHERE user_id = ? AND dollar >= ?
                """,
                (price, user_id, price),
            )
            conn.commit()
            return cur.rowcount > 0

    def exchange_olmos_for_dollars(
        self, user_id: int, olmos_cost: int = 1, dollars_gain: int = 200
    ) -> bool:
        """Convert olmos into dollars atomically if user has enough olmos."""
        with closing(self._connect()) as conn:
            cur = conn.execute(
                """
                UPDATE users
                SET olmos = olmos - ?,
                    dollar = dollar + ?
                WHERE user_id = ? AND olmos >= ?
                """,
                (olmos_cost, dollars_gain, user_id, olmos_cost),
            )
            conn.commit()
            return cur.rowcount > 0

    def buy_next_role_with_olmos(
        self, user_id: int, role_key: str, olmos_cost: int = 1
    ) -> bool:
        """Spend olmos to reserve a role for the next game."""
        with closing(self._connect()) as conn:
            cur = conn.execute(
                """
                UPDATE users
                SET olmos = olmos - ?,
                    next_role = ?
                WHERE user_id = ? AND olmos >= ?
                """,
                (olmos_cost, role_key, user_id, olmos_cost),
            )
            conn.commit()
            return cur.rowcount > 0

    def consume_next_role(self, user_id: int) -> str:
        """Return and clear the user's reserved next_role, if any."""
        with closing(self._connect()) as conn:
            row = conn.execute(
                "SELECT next_role FROM users WHERE user_id = ?",
                (user_id,),
            ).fetchone()
            role = row["next_role"] if row else ""
            if role:
                conn.execute(
                    "UPDATE users SET next_role = '' WHERE user_id = ?",
                    (user_id,),
                )
                conn.commit()
            return role

    def consume_item(self, user_id: int, item_col: str) -> bool:
        """Atomically consume 1 unit of an inventory item if available."""
        allowed_items = {
            "himoya",
            "qotildan_himoya",
            "ovoz_himoya",
            "miltiq",
            "maska",
            "soxta_hujjat",
            "verbena_giyohi",
            "temir_qalqon",
        }
        if item_col not in allowed_items:
            return False
        with closing(self._connect()) as conn:
            cur = conn.execute(
                f"""
                UPDATE users
                SET {item_col} = {item_col} - 1
                WHERE user_id = ? AND {item_col} > 0
                """,
                (user_id,),
            )
            conn.commit()
            return cur.rowcount > 0

    def add_currency(
        self, user_id: int, dollar: int = 0, olmos: int = 0
    ) -> UserProfile:
        """Add dollars or olmos to a user's balance (used by admin commands)."""
        with closing(self._connect()) as conn:
            conn.execute(
                "INSERT OR IGNORE INTO users (user_id) VALUES (?)",
                (user_id,),
            )
            conn.execute(
                """
                UPDATE users
                SET dollar = MAX(0, dollar + ?),
                    olmos = MAX(0, olmos + ?)
                WHERE user_id = ?
                """,
                (dollar, olmos, user_id),
            )
            conn.commit()
        return self.get_user(user_id) or UserProfile(user_id=user_id)

    def get_chat_language(self, chat_id: int) -> Optional[str]:
        with closing(self._connect()) as conn:
            row = conn.execute(
                "SELECT language FROM chats WHERE chat_id = ?",
                (chat_id,),
            ).fetchone()
        if row and row["language"] in SUPPORTED_LANGUAGES:
            return row["language"]
        return None

    def set_chat_language(self, chat_id: int, language: str) -> str:
        if language not in SUPPORTED_LANGUAGES:
            language = DEFAULT_LANGUAGE
        with closing(self._connect()) as conn:
            conn.execute(
                """
                INSERT INTO chats (chat_id, language)
                VALUES (?, ?)
                ON CONFLICT(chat_id) DO UPDATE SET language = excluded.language
                """,
                (chat_id, language),
            )
            conn.commit()
        return language

    def set_chat_url(self, chat_id: int, invite_link: str) -> None:
        if not invite_link:
            return
        with closing(self._connect()) as conn:
            conn.execute(
                """
                INSERT INTO chats (chat_id, invite_link)
                VALUES (?, ?)
                ON CONFLICT(chat_id) DO UPDATE SET invite_link = excluded.invite_link
                """,
                (chat_id, invite_link),
            )
            conn.commit()

    def get_chat_url(self, chat_id: int) -> str:
        with closing(self._connect()) as conn:
            row = conn.execute(
                "SELECT invite_link FROM chats WHERE chat_id = ?",
                (chat_id,),
            ).fetchone()
        return row["invite_link"] if row else ""

    def get_latest_chat_url(self) -> str:
        with closing(self._connect()) as conn:
            row = conn.execute(
                "SELECT invite_link FROM chats WHERE invite_link != '' ORDER BY rowid DESC LIMIT 1"
            ).fetchone()
        return row["invite_link"] if row else ""

    def set_arena_chat(self, chat_id: int, invite_link: str = "") -> None:
        with closing(self._connect()) as conn:
            conn.execute(
                """
                INSERT INTO settings (key, value) VALUES ('arena_chat_id', ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                """,
                (str(chat_id),),
            )
            if invite_link:
                conn.execute(
                    """
                    INSERT INTO settings (key, value) VALUES ('arena_chat_url', ?)
                    ON CONFLICT(key) DO UPDATE SET value = excluded.value
                    """,
                    (invite_link,),
                )
            conn.commit()

    def get_arena_chat(self) -> tuple[Optional[int], str]:
        with closing(self._connect()) as conn:
            id_row = conn.execute(
                "SELECT value FROM settings WHERE key = 'arena_chat_id'"
            ).fetchone()
            url_row = conn.execute(
                "SELECT value FROM settings WHERE key = 'arena_chat_url'"
            ).fetchone()
        cid = int(id_row["value"]) if id_row else None
        url = url_row["value"] if url_row else ""
        return cid, url
