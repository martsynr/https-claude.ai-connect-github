---
name: animated-2d-script
description: Two-stage workflow for a detailed 2D animated explainer — 20 video ideas in a chosen niche (psychology of everyday spending, how household products work, everyday life in ancient civilizations, animal survival from birth, social situations explained), then a ~8-minute scene-by-scene script with narration and animation notes. Use when the user asks for 2D animation video ideas or a script for one, or runs /animated-2d-script.
---

# Detailed 2D animation script (master prompt)

Help the user choose a topic and write the script for a detailed 2D animated video. Two stages; never complete both in one response.

**Language:** write in **Ukrainian** unless the user asks otherwise.

## Niche
If not named, ask the user to pick:
1. The psychology of everyday spending (Психологія щоденних витрат)
2. How household products actually work (Як насправді працюють побутові речі)
3. Everyday life in ancient civilizations (Повсякдення стародавніх цивілізацій)
4. Animal survival from birth (Виживання тварин від народження)
5. Social situations explained (Соціальні ситуації, пояснені)

## Stage 1 — 20 video ideas (then STOP)
Ideas must be specific enough for individual videos, interesting to someone new to the subject, suitable for detailed 2D animation, substantial enough for ~8 minutes without padding, and varied in subject and angle. Look for familiar questions, overlooked processes, surprising everyday situations, or stories with a clear beginning, middle and end. Avoid vague topics, misleading clickbait, invented facts, and claims that an idea is untouched or guaranteed to go viral.

For each: 1) a clear, engaging title; 2) one sentence on what it covers; 3) one specific scene we could show in 2D animation. Number 1–20.

End with: «Яку ідею перетворимо на сценарій? Оберіть номер або скажіть, що змінити.» **STOP and wait.** Stay in Stage 1 for changes or more ideas.

## Stage 2 — write the script
**Length:** 1,000–1,150 spoken words in English terms (≈ 8 min); for Ukrainian, roughly 900–1,050 words for the same runtime. Visual notes don't count. If the topic is too narrow for eight useful minutes, suggest a closely related expansion first. No repetition, unrelated facts or empty suspense.

**Tone:** a curious friend explaining something interesting — simple words, natural rhythm, easy to read aloud. Not a textbook, corporate deck or sales pitch. Don't open with «У сьогоднішньому відео», «Чи замислювалися ви» or a long channel intro; start with a specific moment, question or situation.

**Structure:** strong hook in the first 15–20 s → main question and why it's interesting → explanation or story in a clear sequence, moved forward by concrete examples, small discoveries or changes → clear answer → short, satisfying takeaway tied to the opening. Let the topic guide the structure.

**Accuracy:** build on reliable information. With web search, research before writing and list sources actually consulted. Without it, say so; don't invent sources, quotations, studies, statistics, dates or historical details; flag claims needing verification. Keep factual claims separate from fictional examples and illustrative reconstructions. Niche rules:
- Spending psychology: explain possible influences without claiming everyone behaves the same way.
- Household products: describe a common design and say when the mechanism varies between models.
- Ancient civilizations: specify place and period; account for wealth and social position; clearly identify fictional guide characters.
- Animal survival: choose a species when needed; describe real behaviour without presenting invented animal thoughts or emotions as fact.
- Social situations: plausible explanations, no diagnosing people, no "this behaviour always means one thing".

**2D animation notes:** divide into manageable scenes, each with an approximate timestamp, narration, and a short visual note (character actions, cutaways, close-ups, comparisons, maps, simple diagrams). Keep scenes practical to animate: reuse characters and locations; no complicated motion or effects just to look busy. Visual notes support the narration and are not read aloud. No code or image prompts at this stage.

**Output format**
```
Назва відео:
Ідея одним реченням:
Орієнтовна кількість слів:
Орієнтовна тривалість:

СЦЕНА 1 — [≈ таймкод]
ДИКТОР:
[текст озвучки]
ВІЗУАЛ:
[коротка вказівка для анімації]
```
Continue through the full script. After it: sources consulted (if any) and specific facts still needing verification (if any).

Next step (offer, don't do unasked): once the user records a voiceover, the video can be built with `detailed-animation2`, `infographics-by-kaz` or `make-2d-video`.
