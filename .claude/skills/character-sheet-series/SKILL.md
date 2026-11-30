---
name: character-sheet-series
description: This skill should be used when the user wants a new video in their saved "character sheet" series style (flat cartoon, bold black outlines, cream background, the bearded farmer in overalls and the scientist in a green lab coat), e.g. "новий ролик серії", "зроби ролик у збереженому стилі", "у стилі листів персонажів", "ще один ролик з фермером і науковцем". It starts the project from the character-sheet preset in the GrowKaz Stickman Studio and follows the style rules.
---

# Серія роликів у стилі «Лист персонажів»

Усі ролики серії будуються в GrowKaz Stickman Studio (`growkaz-stickman-studio/`) із пресету `presets/character-sheet/`.
Спершу прочитай `growkaz-stickman-studio/presets/character-sheet/STYLE.md` (палітра, герої, правила) і подивись `reference/*.jpg` та `reference/sample_frames.png`.

## Кроки
1. **Озвучка й текст.** Попроси mp3 і сценарій (або напиши сценарій українською, якщо просять). Без озвучки можна робити лише ескізи кадрів.
2. **Створи проєкт з пресету** (з теки `growkaz-stickman-studio/`):
   `python tools/new_project.py --name <slug> --voice <mp3> --script <txt> --preset character-sheet --title "<Назва>"`
   (ескіз без озвучки: `--duration <сек>` замість `--voice`).
3. **Таймінги й розкадровка** — як у скілі `new-video` (transcribe → beats → story/shots.json).
4. **Шоти** — пиши в `scenes/shots/*.js`, беручи прийоми з `scenes/shots/_examples.js`:
   поле `toonField`, рослини `toonCorn`, таблички `tag`, графік на білій картці, великий план `bigFace`.
   Героїв бери з `scenes/cast.js` (FARMER, SCIENTIST); нові герої — тим самим outfit-форматом.
5. **Рендер, звук, фінал** — скіли `render-video` і `video-sound`.

## Не порушувати
- `config.json`: `"style": "sheet"`, `"skin": "cartoon"`, `"look": "clean"` — не міняти без прохання.
- Увесь текст — у `ui()` шота, не в `draw()`.
- Усе з чорним контуром, кремове тло `#fbf3e4`, без градієнтів, світіння, зерна й віньєтки.
- Якщо рушій студії оновлюють з kit, перенеси назад `engine/skins.js` (скін cartoon), стиль `sheet` в `engine/styles.js`, `engine/looks.js` і хук `ui`/`skin`/`look` у `engine/player.js` та `render.mjs`.
