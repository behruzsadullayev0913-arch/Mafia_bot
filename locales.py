from __future__ import annotations

from typing import Dict, Optional

SUPPORTED_LANGUAGES: Dict[str, Dict[str, str]] = {
    "ru": {"flag": "🇷🇺", "name": "Русский"},
    "en": {"flag": "🇺🇸", "name": "English"},
    "uz": {"flag": "🇺🇿", "name": "O'zbek"},
}

DEFAULT_LANGUAGE = "en"

TEXTS: Dict[str, Dict[str, str]] = {
    "choose_language": {
        "en": "😜 Choose your language",
        "ru": "😜 Choose your language",
        "uz": "😜 Choose your language",
    },
    "main_menu": {
        "en": "Hi there!\nI'm a host-bot for 🤵🏻 Mafia game.",
        "ru": "Привет!\nЯ бот-ведущий для игры в 🤵🏻 Мафию.",
        "uz": "Salom!\nMen 🤵🏻 Mafia o'yini uchun boshlovchi botman.",
    },
    "btn_add_to_chat": {
        "en": "🤵🏻 Add the game to your chat",
        "ru": "🤵🏻 Добавить игру в свой чат",
        "uz": "🤵🏻 O'yinni guruhga qo'shish",
    },
    "btn_enter_chat": {
        "en": "🎲 Enter the chat",
        "ru": "🎲 Войти в чат",
        "uz": "🎲 Chatga kirish",
    },
    "btn_language": {
        "en": "🇺🇸 Language / Language",
        "ru": "🇷🇺 Язык / Language",
        "uz": "🇺🇿 Til / Language",
    },
    "btn_profile": {
        "en": "👤 Profile",
        "ru": "👤 Профиль",
        "uz": "👤 Profil",
    },
    "btn_roles": {
        "en": "🎭 Roles",
        "ru": "🎭 Роли",
        "uz": "🎭 Rollar",
    },
    "btn_shop": {
        "en": "🛒 Shop",
        "ru": "🛒 Магазин",
        "uz": "🛒 Do'kon (Shop)",
    },
    "btn_rules": {
        "en": "📜 Game rules",
        "ru": "📜 Правила игры",
        "uz": "📜 O'yin qoidalari",
    },
    "btn_back": {
        "en": "🔙 Back",
        "ru": "🔙 Назад",
        "uz": "🔙 Orqaga",
    },
    "profile_text": {
        "en": (
            "🆔 <b>ID:</b> <code>{user_id}</code>\n"
            "👤 <b>Name:</b> {full_name}\n\n"
            "💵 <b>Dollar:</b> {dollar}\n"
            "💎 <b>Diamond:</b> {olmos}\n\n"
            "🛡 <b>Protection:</b> {himoya}\n"
            "⛑ <b>Killer protection:</b> {qotildan_himoya}\n"
            "⚖️ <b>Vote protection:</b> {ovoz_himoya}\n"
            "🔫 <b>Rifle:</b> {miltiq}\n"
            "🎭 <b>Mask:</b> {maska}\n"
            "📁 <b>Fake document:</b> {soxta_hujjat}\n"
            "🌿 <b>Vervain herb:</b> {verbena_giyohi}\n"
            "🔰 <b>Iron shield:</b> {temir_qalqon}\n\n"
            "🃏 <b>Next game role:</b> {next_role}\n\n"
            "🎲 <b>Total games:</b> {games_played}\n"
            "🏆 <b>Wins:</b> {wins}"
        ),
        "ru": (
            "🆔 <b>ID:</b> <code>{user_id}</code>\n"
            "👤 <b>Имя:</b> {full_name}\n\n"
            "💵 <b>Доллар:</b> {dollar}\n"
            "💎 <b>Алмаз:</b> {olmos}\n\n"
            "🛡 <b>Защита:</b> {himoya} шт\n"
            "⛑ <b>Защита от киллера:</b> {qotildan_himoya} шт\n"
            "⚖️ <b>Защита от голосования:</b> {ovoz_himoya} шт\n"
            "🔫 <b>Винтовка:</b> {miltiq} шт\n"
            "🎭 <b>Маска:</b> {maska} шт\n"
            "📁 <b>Фальшивый документ:</b> {soxta_hujjat} шт\n"
            "🌿 <b>Трава вербены:</b> {verbena_giyohi} шт\n"
            "🔰 <b>Железный щит:</b> {temir_qalqon} шт\n\n"
            "🃏 <b>Роль в следующей игре:</b> {next_role}\n\n"
            "🎲 <b>Всего игр:</b> {games_played}\n"
            "🏆 <b>Победы:</b> {wins}"
        ),
        "uz": (
            "🆔 <b>ID:</b> <code>{user_id}</code>\n"
            "👤 <b>Ism:</b> {full_name}\n\n"
            "💵 <b>Dollar:</b> {dollar}\n"
            "💎 <b>Olmos:</b> {olmos}\n\n"
            "🛡 <b>Himoya:</b> {himoya} ta\n"
            "⛑ <b>Qotildan himoya:</b> {qotildan_himoya} ta\n"
            "⚖️ <b>Ovoz berishdan himoya:</b> {ovoz_himoya} ta\n"
            "🔫 <b>Miltiq:</b> {miltiq} ta\n"
            "🎭 <b>Maska:</b> {maska} ta\n"
            "📁 <b>Soxta hujjat:</b> {soxta_hujjat} ta\n"
            "🌿 <b>Verbena giyohi:</b> {verbena_giyohi} ta\n"
            "🔰 <b>Temir qalqon:</b> {temir_qalqon} ta\n\n"
            "🃏 <b>Keyingi o'yindagi rol:</b> {next_role}\n\n"
            "🎲 <b>Jami o'yinlar:</b> {games_played}\n"
            "🏆 <b>G'alabalar:</b> {wins}"
        ),
    },
    "roles_list_text": {
        "en": "<b>List of available roles</b>\n\nClick on the role name to see its description",
        "ru": "<b>Список доступных ролей</b>\n\nНажмите на название роли, чтобы увидеть её описание",
        "uz": "<b>Mavjud rollar ro'yxati</b>\n\nTavsifini ko'rish uchun rol nomini bosing",
    },
    "enter_chat_no_link": {
        "en": "🎲 Official game chat link is not configured yet.\nSet <code>GAME_CHAT_URL</code> in your <code>.env</code> file to link your group here.",
        "ru": "🎲 Ссылка на игровой чат пока не настроена.\nУкажите <code>GAME_CHAT_URL</code> в файле <code>.env</code>, чтобы привязать группу.",
        "uz": "🎲 O'yin chati havolasi hali sozlanmagan.\nGuruhni ulash uchun <code>.env</code> fayliga <code>GAME_CHAT_URL</code> ni kiriting.",
    },
    "added_to_group": {
        "en": "🤵🏻 Thanks for adding me! Send /game in this group when you are ready to start Mafia.",
        "ru": "🤵🏻 Спасибо, что добавили меня! Отправьте /game в этой группе, когда будете готовы начать Мафию.",
        "uz": "🤵🏻 Guruhga qo'shganingiz uchun rahmat! Mafia o'yinini boshlash uchun guruhda /game buyrug'ini yuboring.",
    },
    "admin_panel": {
        "en": "👑 <b>Admin Panel</b>\n\nYou are an administrator of this bot.\n👥 Total users: {total_users}",
        "ru": "👑 <b>Панель администратора</b>\n\nВы являетесь администратором этого бота.\n👥 Всего пользователей: {total_users}",
        "uz": "👑 <b>Admin panel</b>\n\nSiz ushbu botning adminisiz.\n👥 Jami foydalanuvchilar: {total_users}",
    },
    "admin_denied": {
        "en": "⛔ You do not have administrator permissions.",
        "ru": "⛔ У вас нет прав администратора.",
        "uz": "⛔ Sizda admin huquqi yo'q.",
    },
    "group_language_saved": {
        "en": "🇺🇸 Group language set to <b>English</b>!\nSend /game to start a Mafia game.",
        "ru": "🇷🇺 Язык группы установлен: <b>Русский</b>!\nОтправьте /game, чтобы начать игру в Мафию.",
        "uz": "🇺🇿 Guruh tili tanlandi: <b>O'zbek</b>!\nMafia o'yinini boshlash uchun /game buyrug'ini bosing.",
    },
    "game_group_only": {
        "en": "🎲 Please use /game inside a group chat.",
        "ru": "🎲 Используйте команду /game в групповом чате.",
        "uz": "🎲 /game buyrug'ini guruh chatida ishlating.",
    },
    "game_lobby_text": {
        "en": "🎲 <b>Registration is in progress</b>\n\nRegistered players:\n{players}\n\nTotal: {count}",
        "ru": "🎲 <b>Идёт регистрация на игру</b>\n\nЗарегистрированные игроки:\n{players}\n\nВсего: {count}",
        "uz": "🎲 <b>Ro'yxatga olish davom etmoqda</b>\n\nRo'yxatdan o'tgan o'yinchilar:\n{players}\n\nJami: {count}",
    },
    "game_no_players": {
        "en": "— No players yet —",
        "ru": "— Пока нет игроков —",
        "uz": "— Hozircha o'yinchi yo'q —",
    },
    "game_btn_join": {
        "en": "🎮 Join game",
        "ru": "🎮 Присоединиться",
        "uz": "🎮 O'yinga qo'shilish",
    },
    "game_btn_go_to_group": {
        "en": "💬 Go to group",
        "ru": "💬 Перейти в группу",
        "uz": "💬 Guruhga o'tish",
    },
    "game_btn_open_miniapp": {
        "en": "📱 Open Mafia Chat (Mini App)",
        "ru": "📱 Открыть чат игры (Mini App)",
        "uz": "📱 O'yin chatini ochish (Mini App)",
    },
    "game_btn_leave": {
        "en": "🚪 Leave game",
        "ru": "🚪 Выйти из игры",
        "uz": "🚪 O'yindan chiqish",
    },
    "game_go_to_group_hint": {
        "en": "💬 Please return to your group chat ({title}) to continue the game.",
        "ru": "💬 Вернитесь в групповой чат ({title}), чтобы продолжить игру.",
        "uz": "💬 O'yinni davom ettirish uchun guruhingizga ({title}) qayting.",
    },
    "game_joined": {
        "en": "✅ You have successfully joined the game!",
        "ru": "✅ Вы успешно присоединились к игре!",
        "uz": "✅ Siz muvaffaqiyatli o'yinga qo'shildingiz!",
    },
    "game_left": {
        "en": "🚪 You left the game!",
        "ru": "🚪 Вы вышли из игры!",
        "uz": "🚪 O'yindan chiqdingiz!",
    },
    "game_btn_start": {
        "en": "🚀 Start game",
        "ru": "🚀 Начать игру",
        "uz": "🚀 O'yinni boshlash",
    },
    "game_btn_cancel": {
        "en": "❌ Cancel",
        "ru": "❌ Отмена",
        "uz": "❌ Bekor qilish",
    },
    "game_btn_add_bot": {
        "en": "🤖 +Test bot",
        "ru": "🤖 +Тест бот",
        "uz": "🤖 +Test bot",
    },
    "game_bot_added": {
        "en": "🤖 Test bot added!",
        "ru": "🤖 Тестовый бот добавлен!",
        "uz": "🤖 Test bot qo'shildi!",
    },
    "game_need_players": {
        "en": "At least 4 players are required to start Mafia.",
        "ru": "Для начала игры нужно минимум 4 игрока.",
        "uz": "O'yinni boshlash uchun kamida 4 ta o'yinchi kerak.",
    },
    "game_started": {
        "en": "🌙 <b>The Mafia game has started!</b>\nRoles have been sent privately to players who started the bot.\nPlayers: {count}",
        "ru": "🌙 <b>Игра Мафия началась!</b>\nРоли отправлены в личные сообщения игрокам.\nИгроков: {count}",
        "uz": "🌙 <b>Mafia o'yini boshlandi!</b>\nRollar botga /start bosgan o'yinchilarga shaxsiy xabarda yuborildi.\nO'yinchilar: {count}",
    },
    "game_your_role": {
        "en": "🎭 Your role in this Mafia game: <b>{role}</b>\n\n{desc}",
        "ru": "🎭 Ваша роль в этой игре: <b>{role}</b>\n\n{desc}",
        "uz": "🎭 Ushbu Mafia o'yinidagi rolingiz: <b>{role}</b>\n\n{desc}",
    },
    "game_cancelled": {
        "en": "❌ Game registration cancelled.",
        "ru": "❌ Набор в игру отменён.",
        "uz": "❌ O'yinga ro'yxatdan o'tish bekor qilindi.",
    },
    "game_already_running": {
        "en": "A game lobby is already active in this group.",
        "ru": "В этой группе уже идёт набор в игру.",
        "uz": "Bu guruhda o'yin ro'yxatdan o'tishi allaqachon ochiq.",
    },
    "game_night_started": {
        "en": "🌙 <b>Night falls...</b>\nActive roles, choose your target below (your choice is hidden from others):",
        "ru": "🌙 <b>Наступает ночь...</b>\nАктивные роли, выберите цель ниже (ваш выбор скрыт от других):",
        "uz": "🌙 <b>Tun tushdi...</b>\nFaol rollar, pastdan nishoningizni tanlang (tanlovingiz boshqalarga ko'rinmaydi):",
    },
    "game_night_sleep": {
        "en": "😴 Your role sleeps at night.",
        "ru": "😴 Ваша роль спит ночью.",
        "uz": "😴 Sizning rolingiz tunda uxlaydi.",
    },
    "game_night_kill_prompt": {
        "en": "🔫 Choose a player to eliminate tonight:",
        "ru": "🔫 Выберите игрока, которого устранить этой ночью:",
        "uz": "🔫 Bu tun yo'q qilinadigan o'yinchini tanlang:",
    },
    "game_night_heal_prompt": {
        "en": "👨🏻‍⚕️ Choose a player to heal tonight:",
        "ru": "👨🏻‍⚕️ Выберите игрока, которого вылечить этой ночью:",
        "uz": "👨🏻‍⚕️ Bu tun davolanadigan o'yinchini tanlang:",
    },
    "game_night_check_prompt": {
        "en": "🕵🏻‍♂️ Choose a player to investigate tonight:",
        "ru": "🕵🏻‍♂️ Выберите игрока для проверки этой ночью:",
        "uz": "🕵🏻‍♂️ Bu tun tekshiriladigan o'yinchini tanlang:",
    },
    "game_night_maniac_prompt": {
        "en": "🔪 Choose a victim to hunt tonight:",
        "ru": "🔪 Выберите жертву на эту ночь:",
        "uz": "🔪 Bu tun ovlanadigan qurbonni tanlang:",
    },
    "game_night_hooker_prompt": {
        "en": "💃🏻 Choose a player to distract (block) tonight:",
        "ru": "💃🏻 Выберите игрока, чтобы заблокировать его действие:",
        "uz": "💃🏻 Tungi harakatini bloklash uchun o'yinchini tanlang:",
    },
    "game_night_lawyer_prompt": {
        "en": "👨🏼‍💼 Choose a player to defend from checks tonight:",
        "ru": "👨🏼‍💼 Выберите игрока, которого прикрыть от проверки:",
        "uz": "👨🏼‍💼 Tekshiruvdan himoya qilinadigan o'yinchini tanlang:",
    },
    "game_night_guard_prompt": {
        "en": "🛡 Choose a player to protect tonight:",
        "ru": "🛡 Выберите игрока для защиты этой ночью:",
        "uz": "🛡 Bu tun qo'riqlanadigan o'yinchini tanlang:",
    },
    "game_night_journalist_prompt": {
        "en": "📰 Choose a player to investigate their team:",
        "ru": "📰 Выберите игрока, чтобы узнать его сторону:",
        "uz": "📰 Qaysi jamoada ekanini bilish uchun o'yinchini tanlang:",
    },
    "game_night_hobo_prompt": {
        "en": "🧙🏻‍♂️ Choose a player's house to watch tonight:",
        "ru": "🧙🏻‍♂️ Выберите игрока, за домом которого проследить:",
        "uz": "🧙🏻‍♂️ Uyini kuzatish uchun o'yinchini tanlang:",
    },
    "game_check_result": {
        "en": "🔍 Investigation result: <b>{name}</b> is {role}.",
        "ru": "🔍 Результат проверки: <b>{name}</b> — {role}.",
        "uz": "🔍 Tekshiruv natijasi: <b>{name}</b> — {role}.",
    },
    "game_hobo_result": {
        "en": "🧙🏻‍♂️ You watched <b>{name}</b>: visitors tonight — {visitors}.",
        "ru": "🧙🏻‍♂️ Вы следили за <b>{name}</b>: ночью приходили — {visitors}.",
        "uz": "🧙🏻‍♂️ <b>{name}</b> uyiga tunda kelganlar: {visitors}.",
    },
    "game_item_saved": {
        "en": "🛡 <b>{name}</b> survived the attack using a protection item!",
        "ru": "🛡 <b>{name}</b> выжил(а) благодаря защитному предмету!",
        "uz": "🛡 <b>{name}</b> himoya buyumi tufayli hujumdan omon qoldi!",
    },
    "game_vote_saved": {
        "en": "⚖️ <b>{name}</b> used Vote Protection and avoided elimination!",
        "ru": "⚖️ <b>{name}</b> использовал(а) защиту от голосования и спасся(лась)!",
        "uz": "⚖️ <b>{name}</b> ovoz berishdan himoya buyumi bilan omon qoldi!",
    },
    "game_win_maniac": {
        "en": "🔪 <b>Maniac wins!</b>\nEveryone else has been eliminated.",
        "ru": "🔪 <b>Маньяк победил!</b>\nВсе остальные устранены.",
        "uz": "🔪 <b>Manyak g'alaba qozondi!</b>\nBarcha raqiblar yo'q qilindi.",
    },
    "game_win_suicide": {
        "en": "🤦🏼‍♂️ <b>Suicide wins!</b>\nThe town lynched {name}.",
        "ru": "🤦🏼‍♂️ <b>Самоубийца победил!</b>\nГород казнил {name}.",
        "uz": "🤦🏼‍♂️ <b>Suidsid g'alaba qozondi!</b>\nShahar {name} ni osdi.",
    },
    "game_discussion_prompt": {
        "en": "💬 <b>Day discussion has started in the group!</b>\nDiscuss here and vote below:",
        "ru": "💬 <b>Дневное обсуждение началось в группе!</b>\nОбсуждайте здесь и голосуйте ниже:",
        "uz": "💬 <b>Kunduzgi muhokama guruhda boshlandi!</b>\nShu yerda muhokama qilib, pastda ovoz bering:",
    },
    "game_dead_cannot_chat": {
        "en": "💀 You are eliminated and cannot write in the discussion.",
        "ru": "💀 Вы выбыли из игры и не можете писать в обсуждении.",
        "uz": "💀 Siz o'yindan chiqqansiz, muhokamada yoza olmaysiz.",
    },
    "game_night_choice_saved": {
        "en": "✅ Your night choice has been saved.",
        "ru": "✅ Ваш ночной выбор сохранён.",
        "uz": "✅ Tungi tanlovingiz qabul qilindi.",
    },
    "game_day_killed": {
        "en": "☀️ <b>Morning has come!</b>\n💀 <b>{name}</b> ({role}) was eliminated tonight.",
        "ru": "☀️ <b>Наступило утро!</b>\n💀 Этой ночью был убит <b>{name}</b> ({role}).",
        "uz": "☀️ <b>Tong otdi!</b>\n💀 Tunda <b>{name}</b> ({role}) o'ldirildi.",
    },
    "game_day_peaceful": {
        "en": "☀️ <b>Morning has come!</b>\n✨ No one died tonight.",
        "ru": "☀️ <b>Наступило утро!</b>\n✨ Этой ночью никто не погиб.",
        "uz": "☀️ <b>Tong otdi!</b>\n✨ Bu tun hech kim halok bo'lmadi.",
    },
    "game_vote_prompt": {
        "en": "⚖️ <b>Day voting</b>\nChoose who to lynch (alive players only):",
        "ru": "⚖️ <b>Дневное голосование</b>\nВыберите, кого казнить (голосуют только живые):",
        "uz": "⚖️ <b>Kunduzgi ovoz berish</b>\nKimni osishni tanlang (faqat tirik o'yinchilar ovoz beradi):",
    },
    "game_vote_skip": {
        "en": "⏭ Skip vote",
        "ru": "⏭ Воздержаться",
        "uz": "⏭ Ovoz bermaslik",
    },
    "game_vote_alive_only": {
        "en": "Only alive players in this game can vote.",
        "ru": "Голосовать могут только живые участники игры.",
        "uz": "Faqat o'yindagi tirik o'yinchilar ovoz bera oladi.",
    },
    "game_vote_recorded": {
        "en": "✅ Vote recorded!",
        "ru": "✅ Голос учтён!",
        "uz": "✅ Ovozingiz qabul qilindi!",
    },
    "game_lynched": {
        "en": "⚖️ By town vote, <b>{name}</b> ({role}) was eliminated.",
        "ru": "⚖️ По итогам голосования <b>{name}</b> ({role}) казнён.",
        "uz": "⚖️ Ovoz berish natijasida <b>{name}</b> ({role}) o'yindan chiqarildi.",
    },
    "game_vote_tied": {
        "en": "⚖️ Voting ended in a tie or no one was lynched.",
        "ru": "⚖️ Голосование завершилось ничьей, никто не казнён.",
        "uz": "⚖️ Ovozlar teng keldi, hech kim o'yindan chiqarilmadi.",
    },
    "game_win_town": {
        "en": "🏆 <b>Town wins!</b>\nAll Mafia members have been eliminated.",
        "ru": "🏆 <b>Победа мирных жителей!</b>\nВся мафия устранена.",
        "uz": "🏆 <b>Tinch aholi g'alaba qozondi!</b>\nBarcha mafiya yo'q qilindi.",
    },
    "game_win_mafia": {
        "en": "🤵🏻 <b>Mafia wins!</b>\nMafia has taken control of the city.",
        "ru": "🤵🏻 <b>Победа мафии!</b>\nМафия захватила город.",
        "uz": "🤵🏻 <b>Mafiya g'alaba qozondi!</b>\nMafiya shaharni egalladi.",
    },
    "game_stopped": {
        "en": "🛑 Game stopped.",
        "ru": "🛑 Игра остановлена.",
        "uz": "🛑 O'yin to'xtatildi.",
    },
    "game_no_active": {
        "en": "There is no active game in this group.",
        "ru": "В этой группе нет активной игры.",
        "uz": "Bu guruhda faol o'yin yo'q.",
    },
    "shop_text": {
        "en": (
            "🛒 <b>Mafia Shop</b>\n\n"
            "💵 <b>Your Dollars:</b> {dollar}\n"
            "💎 <b>Diamond:</b> {olmos}\n\n"
            "💡 Earn Dollars by playing Mafia (+25 💵 per game, +75 💵 bonus for winning) or exchange 1 💎 for 200 💵 or a guaranteed role!\n\n"
            "Choose an item to buy:"
        ),
        "ru": (
            "🛒 <b>Магазин Мафии</b>\n\n"
            "💵 <b>Ваши Доллары:</b> {dollar}\n"
            "💎 <b>Алмазы:</b> {olmos}\n\n"
            "💡 Зарабатывайте Доллары в играх (+25 💵 за игру, +75 💵 за победу) или меняйте 1 💎 на 200 💵 либо роль на следующую игру!\n\n"
            "Выберите предмет для покупки:"
        ),
        "uz": (
            "🛒 <b>Mafia Do'koni (Shop)</b>\n\n"
            "💵 <b>Dollarlaringiz:</b> {dollar}\n"
            "💎 <b>Olmos:</b> {olmos}\n\n"
            "💡 Dollarlarni o'ynab ishlab toping (+25 💵 o'yin uchun, +75 💵 g'alaba uchun) yoki 1 💎 Olmosni 200 💵 ga almashtiring / keyingi o'yin rolini sotib oling!\n\n"
            "Sotib olish uchun mahsulotni tanlang:"
        ),
    },
    "shop_btn_exchange_gem": {
        "en": "💎 1 ➡ 200 💵",
        "ru": "💎 1 ➡ 200 💵",
        "uz": "💎 1 ➡ 200 💵",
    },
    "shop_btn_buy_role": {
        "en": "🃏 Next game role (1 💎)",
        "ru": "🃏 Роль на след. игру (1 💎)",
        "uz": "🃏 Keyingi o'yin roli (1 💎)",
    },
    "shop_choose_role": {
        "en": "🃏 <b>Choose your role for the next game</b> (Cost: 1 💎):",
        "ru": "🃏 <b>Выберите роль на следующую игру</b> (Цена: 1 💎):",
        "uz": "🃏 <b>Keyingi o'yin uchun rolingizni tanlang</b> (Narxi: 1 💎):",
    },
    "shop_exchanged_gem": {
        "en": "✅ Exchanged 1 💎 for 200 💵!",
        "ru": "✅ Обменено: 1 💎 на 200 💵!",
        "uz": "✅ 1 💎 Olmos 200 💵 ga almashtirildi!",
    },
    "shop_role_bought": {
        "en": "✅ Reserved role for next game: {role}!",
        "ru": "✅ Роль на следующую игру выбрана: {role}!",
        "uz": "✅ Keyingi o'yin uchun rol tanlandi: {role}!",
    },
    "shop_not_enough_gem": {
        "en": "❌ Not enough Diamonds! Need 1 💎.",
        "ru": "❌ Недостаточно Алмазов! Нужно 1 💎.",
        "uz": "❌ Olmos yetarli emas! Kamida 1 💎 kerak.",
    },
    "shop_bought": {
        "en": "✅ Purchased {item} for {price} 💵!",
        "ru": "✅ Куплено: {item} за {price} 💵!",
        "uz": "✅ {item} {price} 💵 ga sotib olindi!",
    },
    "shop_not_enough": {
        "en": "❌ Not enough Dollars! Need {price} 💵.",
        "ru": "❌ Недостаточно Долларов! Нужно {price} 💵.",
        "uz": "❌ Dollar yetarli emas! {price} 💵 kerak.",
    },
    "rules_text": {
        "en": (
            "📜 <b>Mafia Game Rules</b>\n\n"
            "1️⃣ <b>Registration:</b> Add the bot to a group, choose the language, and send /game.\n"
            "2️⃣ <b>Night:</b> Mafia chooses a victim, Doctor heals one player.\n"
            "3️⃣ <b>Day:</b> Alive players discuss in the group and vote.\n"
            "4️⃣ <b>Elimination:</b> Eliminated players cannot vote.\n"
            "5️⃣ <b>Victory:</b> Town wins if all Mafia are eliminated. Mafia wins if they equal or outnumber Town."
        ),
        "ru": (
            "📜 <b>Правила игры Мафия</b>\n\n"
            "1️⃣ <b>Регистрация:</b> Добавьте бота в группу, выберите язык и отправьте /game.\n"
            "2️⃣ <b>Ночь:</b> Мафия выбирает жертву, Доктор лечит одного игрока.\n"
            "3️⃣ <b>День:</b> Живые игроки обсуждают в группе и голосуют.\n"
            "4️⃣ <b>Выбывание:</b> Выбывшие игроки не участвуют в голосовании.\n"
            "5️⃣ <b>Победа:</b> Мирные побеждают, если устранена вся мафия. Мафия побеждает, когда сравнивается по числу с мирными."
        ),
        "uz": (
            "📜 <b>Mafia o'yini qoidalari</b>\n\n"
            "1️⃣ <b>Ro'yxatdan o'tish:</b> Botni guruhga qo'shing, tilni tanlang va /game buyrug'ini yuboring.\n"
            "2️⃣ <b>Tun:</b> Mafiya qurbonni tanlaydi, Doktor bir o'yinchini davolaydi.\n"
            "3️⃣ <b>Kunduz:</b> Tirik o'yinchilar guruhda muhokama qilib, ovoz beradi.\n"
            "4️⃣ <b>O'yindan chiqish:</b> Yutqazgan o'yinchilar ovoz bera olmaydi.\n"
            "5️⃣ <b>G'alaba:</b> Barcha mafiya yo'q qilinsa tinch aholi, mafiya soni tinch aholiga tenglashsa mafiya g'alaba qozonadi."
        ),
    },
    "game_host_only": {
        "en": "⛔ Only the player who opened this room can start or cancel the game!",
        "ru": "⛔ Начать или отменить игру может только создатель комнаты!",
        "uz": "⛔ O'yinni faqat xonani ochgan odam boshlashi yoki bekor qilishi mumkin!",
    },
    "game_not_authorized": {
        "en": "⛔ Only authorized hosts/admins can start a Mafia game with /game.",
        "ru": "⛔ Начать игру командой /game могут только назначенные ведущие или админы.",
        "uz": "⛔ /game orqali o'yinni faqat adminlar va ruxsat berilgan boshlovchilar boshlay oladi.",
    },
    "admin_host_usage": {
        "en": "Usage: /addhost <user_id or @username> (or /removehost <user_id or @username>)",
        "ru": "Использование: /addhost <user_id или @username> (или /removehost ...)",
        "uz": "Foydalanish: /addhost <user_id yoki @username> (yoki /removehost <user_id yoki @username>)",
    },
    "admin_host_added": {
        "en": "✅ Host permission granted to <code>{target}</code>.",
        "ru": "✅ Право запускать игры выдано: <code>{target}</code>.",
        "uz": "✅ <code>{target}</code> ga o'yin boshlash huquqi berildi.",
    },
    "admin_host_removed": {
        "en": "🚫 Host permission removed from <code>{target}</code>.",
        "ru": "🚫 Право запускать игры снято с <code>{target}</code>.",
        "uz": "🚫 <code>{target}</code> dan o'yin boshlash huquqi olindi.",
    },
    "admin_hosts_list": {
        "en": "🎮 <b>Authorized game hosts:</b>\n{hosts}",
        "ru": "🎮 <b>Имеющие право запускать игры:</b>\n{hosts}",
        "uz": "🎮 <b>O'yin boshlay oladiganlar:</b>\n{hosts}",
    },
    "admin_setchat_usage": {
        "en": "Usage: /setchat <https://t.me/...>",
        "ru": "Использование: /setchat <https://t.me/...>",
        "uz": "Foydalanish: /setchat <https://t.me/...>",
    },
    "admin_setchat_saved": {
        "en": "✅ Group link saved: {url}",
        "ru": "✅ Ссылка на группу сохранена: {url}",
        "uz": "✅ Guruh havolasi saqlandi: {url}",
    },
    "admin_setarena_saved": {
        "en": "✅ This group is now set as the <b>Mafia Arena</b> (discussion & game chat)!",
        "ru": "✅ Эта группа назначена <b>Игровой ареной</b> (чат для обсуждения и игры)!",
        "uz": "✅ Ushbu guruh <b>Mafia o'yin va muhokama arenasi</b> sifatida belgilandi!",
    },
    "game_moved_to_arena": {
        "en": "🎮 <b>Mafia game has started!</b>\nAll night actions, discussion, and voting are taking place in the Arena group.",
        "ru": "🎮 <b>Игра Мафия началась!</b>\nНочные действия, обсуждение и голосование проходят в группе Арены.",
        "uz": "🎮 <b>Mafia o'yini boshlandi!</b>\nMuhokama, ovoz berish va o'yin jarayoni Mafia guruhida davom etmoqda.",
    },
    "game_host_dm_controls": {
        "en": "🎮 <b>Room Controls</b>\nOnce players have joined in the group, start or cancel the game from here:",
        "ru": "🎮 <b>Управление комнатой</b>\nКогда игроки соберутся в группе, начните или отмените игру здесь:",
        "uz": "🎮 <b>Xona boshqaruvi</b>\nO'yinchilar guruhda yig'ilgach, shu yerdan o'yinni boshlashingiz yoki bekor qilishingiz mumkin:",
    },
}


ROLES_ORDER: tuple[str, ...] = (
    "townie",
    "don",
    "mafia",
    "detective",
    "sergeant",
    "doctor",
    "maniac",
    "hooker",
    "lawyer",
    "suicide",
    "hobo",
    "lucky",
    "kamikaze",
    "journalist",
    "bodyguard",
    "mayor",
)

ROLES: Dict[str, Dict[str, Dict[str, str]]] = {
    "townie": {
        "en": {"label": "👨🏼 Townie", "desc": "Ordinary peaceful citizen. Has no night abilities, but votes during the day to find and eliminate the Mafia."},
        "ru": {"label": "👨🏼 Мирный житель", "desc": "Обычный мирный житель. Ночью спит, а днём участвует в голосовании, чтобы найти мафию."},
        "uz": {"label": "👨🏼 Tinch aholi", "desc": "Oddiy tinch fuqaro. Tunda maxsus harakati yo'q, kunduzi mafiyani topish uchun ovoz beradi."},
    },
    "don": {
        "en": {"label": "🤵🏻 Don", "desc": "Leader of the Mafia. Chooses the Mafia's target at night and can check players to find the Detective."},
        "ru": {"label": "🤵🏻 Дон", "desc": "Глава мафии. Выбирает жертву мафии ночью и может искать Комиссара."},
        "uz": {"label": "🤵🏻 Don", "desc": "Mafiya boshlig'i. Tunda mafiya qurbonini tanlaydi va Komissarni qidiradi."},
    },
    "mafia": {
        "en": {"label": "🤵🏼 Mafia", "desc": "Member of the Mafia clan. Follows the Don's orders and eliminates citizens at night."},
        "ru": {"label": "🤵🏼 Мафия", "desc": "Член мафиозного клана. Выполняет приказы Дона и устраняет мирных жителей ночью."},
        "uz": {"label": "🤵🏼 Mafiya", "desc": "Mafiya a'zosi. Don bilan birga tunda tinch aholini yo'q qilishda qatnashadi."},
    },
    "detective": {
        "en": {"label": "🕵🏻‍♂️ Detective", "desc": "Checks one player each night to learn their role, or can shoot a suspected Mafia member."},
        "ru": {"label": "🕵🏻‍♂️ Комиссар", "desc": "Каждую ночь проверяет одного игрока или может выстрелить в подозреваемого."},
        "uz": {"label": "🕵🏻‍♂️ Komissar", "desc": "Har tunda bir o'yinchini tekshirib rolini aniqlaydi yoki shubhali o'yinchiga o'q uzadi."},
    },
    "sergeant": {
        "en": {"label": "👮🏻‍♂️ Sergeant", "desc": "Assistant to the Detective. Sees the Detective's check results and takes over if the Detective dies."},
        "ru": {"label": "👮🏻‍♂️ Сержант", "desc": "Помощник Комиссара. Видит результаты проверок и заменяет Комиссара в случае его гибели."},
        "uz": {"label": "👮🏻‍♂️ Serjant", "desc": "Komissar yordamchisi. Tekshiruv natijalarini ko'radi va Komissar vafot etsa, uning o'rnini egallaydi."},
    },
    "doctor": {
        "en": {"label": "👨🏻‍⚕️ Doctor", "desc": "Heals one player each night, saving them from an attack."},
        "ru": {"label": "👨🏻‍⚕️ Доктор", "desc": "Каждую ночь лечит одного игрока, спасая его от ночного нападения."},
        "uz": {"label": "👨🏻‍⚕️ Doktor", "desc": "Har tunda bir o'yinchini davolab, tungi hujumdan saqlab qoladi."},
    },
    "maniac": {
        "en": {"label": "🔪 Maniac", "desc": "Neutral solo killer. Hunts alone every night and wins if all other players are eliminated."},
        "ru": {"label": "🔪 Маньяк", "desc": "Нейтральный одиночка. Охотится каждую ночь и побеждает, если останется последним."},
        "uz": {"label": "🔪 Manyak", "desc": "Yolg'iz qotil. Har tunda o'ziga qurbon tanlaydi va barcha raqiblarni yo'q qilsa g'olib bo'ladi."},
    },
    "hooker": {
        "en": {"label": "💃🏻 Hooker", "desc": "Distracts one player at night, blocking their night action and vote."},
        "ru": {"label": "💃🏻 Любовница", "desc": "Отвлекает одного игрока ночью, блокируя его ночное действие."},
        "uz": {"label": "💃🏻 Ma'shuqa", "desc": "Tunda bir o'yinchini chalg'itib, uning tungi harakatini bloklaydi."},
    },
    "lawyer": {
        "en": {"label": "👨🏼‍💼 Lawyer", "desc": "Works with the Mafia. Defends one Mafia member so they appear innocent to checks or voting."},
        "ru": {"label": "👨🏼‍💼 Адвокат", "desc": "Помогает мафии. Защищает выбранного игрока, делая его невиновным при проверке."},
        "uz": {"label": "👨🏼‍💼 Advokat", "desc": "Mafiya tarafdori. Tanlangan o'yinchini tekshiruvlarda begunoh qilib ko'rsatadi."},
    },
    "suicide": {
        "en": {"label": "🤦🏼‍♂️ Suicide", "desc": "Neutral role. Wins immediately if voted out by the town during the day."},
        "ru": {"label": "🤦🏼‍♂️ Самоубийца", "desc": "Нейтральная роль. Побеждает, если жители казнят его на дневном голосовании."},
        "uz": {"label": "🤦🏼‍♂️ Suidsid", "desc": "Neytral rol. Agar kunduzgi ovoz berishda osilsa, darhol g'alaba qozonadi."},
    },
    "hobo": {
        "en": {"label": "🧙🏻‍♂️ Hobo", "desc": "Wanders around at night looking for bottles and may witness who visited a player."},
        "ru": {"label": "🧙🏻‍♂️ Бомж", "desc": "Бродит по ночам в поисках бутылок и может увидеть, кто приходил к игроку."},
        "uz": {"label": "🧙🏻‍♂️ Daydi", "desc": "Tunda shisha izlab yuradi va tanlangan o'yinchining uyiga kim kelganini ko'rishi mumkin."},
    },
    "lucky": {
        "en": {"label": "🤞🏻 Lucky", "desc": "Peaceful role with a chance to survive a night attack thanks to sheer luck."},
        "ru": {"label": "🤞🏻 Счастливчик", "desc": "Мирный житель, которому может повезти выжить при ночном покушении."},
        "uz": {"label": "🤞🏻 Omadli", "desc": "Tinch aholi roli. Omadi tufayli tungi hujumdan omon qolish imkoniyatiga ega."},
    },
    "kamikaze": {
        "en": {"label": "💣 Kamikaze", "desc": "If eliminated or lynched, takes the player who caused their death down with them."},
        "ru": {"label": "💣 Камикадзе", "desc": "При гибели или казни забирает с собой игрока, ставшего причиной его смерти."},
        "uz": {"label": "💣 Kamikadze", "desc": "O'ldirilganda yoki osilganda o'zining o'limiga sababchi bo'lgan o'yinchini ham olib ketadi."},
    },
    "journalist": {
        "en": {"label": "📰 Journalist", "desc": "Interviews two players at night to find out whether they are on the same team."},
        "ru": {"label": "📰 Журналист", "desc": "Ночью сравнивает двух игроков и узнаёт, в одной ли они команде."},
        "uz": {"label": "📰 Jurnalist", "desc": "Tunda ikki o'yinchini solishtirib, ular bir jamoada ekanligini aniqlaydi."},
    },
    "bodyguard": {
        "en": {"label": "🛡 Bodyguard", "desc": "Protects one player at night, taking the fatal blow instead of them."},
        "ru": {"label": "🛡 Телохранитель", "desc": "Защищает одного игрока ночью, принимая удар на себя."},
        "uz": {"label": "🛡 Qo'riqchi", "desc": "Tunda bir o'yinchini qo'riqlaydi va hujum bo'lsa zarbani o'ziga oladi."},
    },
    "mayor": {
        "en": {"label": "🏛 Mayor", "desc": "Leader of the town whose vote counts for two during the day."},
        "ru": {"label": "🏛 Мэр", "desc": "Глава города, чей голос на дневном суде считается за два."},
        "uz": {"label": "🏛 Mer", "desc": "Shahar hokimi. Kunduzgi ovoz berishda uning ovozi ikkita hisoblanadi."},
    },
}


DANGEROUS_ROLES: frozenset[str] = frozenset(
    {"don", "mafia", "maniac", "hooker", "lawyer", "suicide", "kamikaze"}
)

SHOP_ITEMS: tuple[tuple[str, int, Dict[str, str]], ...] = (
    ("himoya", 50, {"en": "🛡 Protection", "ru": "🛡 Защита", "uz": "🛡 Himoya"}),
    ("qotildan_himoya", 100, {"en": "⛑ Killer protection", "ru": "⛑ Защита от киллера", "uz": "⛑ Qotildan himoya"}),
    ("ovoz_himoya", 100, {"en": "⚖️ Vote protection", "ru": "⚖️ Защита от голоса", "uz": "⚖️ Ovoz berishdan himoya"}),
    ("miltiq", 150, {"en": "🔫 Rifle", "ru": "🔫 Винтовка", "uz": "🔫 Miltiq"}),
    ("maska", 80, {"en": "🎭 Mask", "ru": "🎭 Маска", "uz": "🎭 Maska"}),
    ("soxta_hujjat", 120, {"en": "📁 Fake document", "ru": "📁 Фальшивый документ", "uz": "📁 Soxta hujjat"}),
    ("verbena_giyohi", 90, {"en": "🌿 Vervain herb", "ru": "🌿 Трава вербены", "uz": "🌿 Verbena giyohi"}),
    ("temir_qalqon", 200, {"en": "🔰 Iron shield", "ru": "🔰 Железный щит", "uz": "🔰 Temir qalqon"}),
)


def get_shop_item(item_key: str, lang: str) -> Optional[tuple[int, str]]:
    """Return (price, localized_name) for a shop item key."""
    for key, price, names in SHOP_ITEMS:
        if key == item_key:
            return price, names.get(lang) or names[DEFAULT_LANGUAGE]
    return None


def get_role_info(role_key: str, lang: str) -> Optional[Dict[str, str]]:
    """Return localized label and description for a role key."""
    role = ROLES.get(role_key)
    if not role:
        return None
    return role.get(lang) or role[DEFAULT_LANGUAGE]


def get_text(key: str, lang: str) -> str:
    """Return localized text for the given key and language code."""
    entry = TEXTS.get(key)
    if not entry:
        return key
    if lang in entry:
        return entry[lang]
    return entry[DEFAULT_LANGUAGE]


def get_language_label(lang: str) -> str:
    """Return flag + native language name."""
    info = SUPPORTED_LANGUAGES.get(lang, SUPPORTED_LANGUAGES[DEFAULT_LANGUAGE])
    return f"{info['flag']} {info['name']}"
