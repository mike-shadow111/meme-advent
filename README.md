# Мемный адвент 2026

31 конверт — 31 мем Рунета 2026 года. Конверт N открывается N декабря в 00:00 по Москве.

## Как устроена защита от «подглядывания»
Содержимое конвертов лежит в репозитории только в зашифрованном виде (`content/days.enc.json`, AES-256-GCM).
Ключ хранится в переменной окружения Vercel `ADVENT_KEY`. Серверная функция `/api/day` расшифровывает конверт только после
00:00 по Москве его дня, раньше она отвечает 404. Будущих конвертов нет ни в исходниках, ни в ответах сервера.

## Запуск (Vercel)
1. Add New → Project → выбрать этот репозиторий, Framework: Other.
2. Environment Variables: `ADVENT_KEY` = ключ. Deploy.

## Как добавить видео или поменять текст
Правится приватный `plain.json` (его нет в репо), затем: `ADVENT_KEY=... python tools/encrypt.py plain.json`, commit, push.
Поле `media`: `{"kind":"vk","url":"https://vk.com/video_ext.php?...","ratio":"h"}`. Разрешены vk.com, vkvideo.ru, www.youtube.com, rutube.ru.
