# Mafia Host Bot

Telegram Mafia o'yini uchun ko'p tilli (`🇷🇺 Русский`, `🇺🇸 English`, `🇺🇿 O'zbek`) boshlovchi bot.

## Ishga tushirish

1. `.env.example` faylidan `.env` yarating va `@BotFather` dan olingan tokenni kiriting:
   ```powershell
   Copy-Item .env.example .env
   ```
2. Virtual muhitni faollashtiring va botni ishga tushiring:
   ```powershell
   .\.venv\Scripts\python.exe bot.py
   ```

## Testlarni ishga tushirish

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```
