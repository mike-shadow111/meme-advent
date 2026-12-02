# Мемный адвент 2026

31 конверт — 31 мем Рунета 2026 года. Конверт N открывается N декабря в 00:00 по Москве.

## Как устроена защита от «подглядывания»
Содержимое конвертов лежит в репозитории только в зашифрованном виде (`content/days.enc.json`, AES-256-GCM).
Ключ хранится в секрете GitHub Actions `ADVENT_KEY`. Каждую полночь по Москве workflow расшифровывает только открытые дни
и публикует их. В опубликованном сайте будущих конвертов нет вообще: их нельзя достать ни через DevTools, ни через исходники.

## Запуск
1. Settings → Pages → Source: GitHub Actions.
2. Settings → Secrets and variables → Actions → New secret: `ADVENT_KEY` = значение ключа.
3. Actions → «Open today's envelope» → Run workflow.

GitHub запускает расписание с задержкой (обычно минуты), поэтому конверт может появиться в 00:05–00:30. Для запаса в workflow четыре запуска за ночь.

## Как добавить видео или поменять текст
Правится приватный `plain.json` (его нет в репо), затем: `ADVENT_KEY=... python tools/encrypt.py plain.json`, commit, push.
Поле `media`: `{"kind":"vk","url":"https://vk.com/video_ext.php?...","ratio":"h"}`. Разрешены vk.com, vkvideo.ru, www.youtube.com, rutube.ru.
