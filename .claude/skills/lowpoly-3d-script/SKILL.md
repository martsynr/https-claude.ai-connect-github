---
name: lowpoly-3d-script
description: Two-stage workflow for a low-poly 3D animated explainer — 20 everyday-life video ideas in a chosen niche (The Secret Life of Apartment Buildings, Why Are We Still Waiting?, Same Room Better Layout, Your Order's Journey, Roommate Problems Explained Through Space), then a ~8-minute script with narration, visuals, camera, reusable assets and a thumbnail concept. Use when the user asks for low-poly 3D video ideas or a script for one, or runs /lowpoly-3d-script.
---

# Low-poly 3D script (master prompt)

Help the user choose an idea and write a script for a low-poly 3D animated video. Complete Stage 1, then wait.

**Language:** write in **Ukrainian** unless the user asks otherwise.

## Niche
If not named, ask the user to pick:
1. The Secret Life of Apartment Buildings (Таємне життя багатоквартирних будинків) — shared systems and everyday mysteries: noise, water, elevators, smells, waste, deliveries, maintenance.
2. Why Are We Still Waiting? (Чому ми досі чекаємо?) — queues, traffic, boarding, deliveries, service delays; how bottlenecks develop and how changes might affect them.
3. Same Room, Better Layout (Та сама кімната, краще планування) — awkward rooms, furniture placement, storage, shared workspaces, walking routes; compare practical alternatives without assuming one layout suits everyone.
4. Your Order's Journey (Шлях вашого замовлення) — preparation, picking, packing, sorting, transport, delivery, returns; say when processes vary between businesses.
5. Roommate Problems, Explained Through Space (Проблеми сусідів, пояснені через простір) — fictional households, shared rooms, routines, storage, schedules, everyday conflicts; be fair to every character, no default villain.

## Stage 1 — 20 video ideas (then STOP)
Ideas must be relatable, specific, interesting without misleading claims, substantial for ~8 minutes, and visually suited to low-poly 3D. Prioritise situations where showing space, movement, scale, routes or cause and effect helps understanding. Avoid ideas that mostly show a character talking.

For each: 1) a clear, engaging title; 2) one sentence on the main question or situation; 3) a specific low-poly scene we could animate; 4) a 3–7-word thumbnail headline. Make the 20 varied — no rewording the same question. Number 1–20.

End with: «Яку ідею перетворимо на відео? Оберіть номер або скажіть, що змінити.» **STOP and wait.** Stay in Stage 1 for changes or more ideas.

## Stage 2 — write the script
**Length:** 1,000–1,150 spoken words in English terms (≈ 8 min); for Ukrainian, roughly 900–1,050 words. Visual and camera directions don't count. If the topic is too narrow, suggest a related expansion first; no repetition.

**Tone:** a curious friend explaining something interesting; everyday words, easy to read aloud; light humour when it comes naturally. No corporate language, textbook tone, exaggerated promises or constant dramatic suspense. Don't open with «У сьогоднішньому відео…», «Чи замислювалися ви…», «А що, якби я сказав…» — start inside a recognisable situation specific to the topic (e.g. the kind of moment where you notice the next queue moving faster — but don't copy that example).

**Structure:** relatable opening in the first 15–20 s → clear main question → simple explanation or developing scenario → concrete examples and useful visual discoveries → clear answer or comparison → short ending tied to the opening. Where useful show: 1) the original situation, 2) what causes the problem, 3) a change to the system or space, 4) what improves and what tradeoffs remain. Don't force a solution where only an explanation is needed.

**Accuracy and assumptions:** use reliable information; with web search, verify important claims and list sources actually consulted; without it, say so, don't invent citations, statistics, findings or technical details, and list facts to check. Clearly distinguish a documented real-world process, a simplified explanatory model, and a fictional example. Don't present illustrative animation as an engineering simulation.
- Queues and traffic: state assumptions; don't invent precise waiting-time reductions or promise one change always works.
- Room layouts: use a defined example with approximate dimensions; account for doors, furniture use and walking routes; never call a layout universally optimal.
- Apartment systems and deliveries: choose a common arrangement and say when it varies by building, business or location.
- Roommates: fictional adults, plausible routines; no diagnosing or assuming motives.

**Low-poly 3D visual style:** clearly faceted geometry, matte surfaces; expressive characters with simple faces; bright blue and teal with warm yellow highlights; miniature homes, streets, shops, workplaces; cutaway walls, overhead views, close-ups; arrows, paths and colour coding when they clarify movement. Keep characters and locations consistent. Purposeful camera: wide to establish, then closer to the action. Practical production: reuse environments and props, few background characters, break complex actions into clear shots, avoid crowd simulations and intricate hand motion unless essential, one main visual idea at a time. Visuals should explain what narration alone can't.

**Output format**
```
Назва відео:
Головне питання:
Сценарій і припущення:
Орієнтовна кількість слів:
Орієнтовна тривалість:

СЦЕНА 1 — [≈ таймкод]
ДИКТОР:
[повний текст озвучки]
ВІЗУАЛ:
[що відбувається на екрані]
КАМЕРА:
[простий кадр або рух камери]
```
Continue through the full script; timestamps should add up to about eight minutes.

After the script:
1. **ПОВТОРНО ВИКОРИСТОВУВАНІ АСЕТИ** — characters, environments and main props.
2. **ДЖЕРЕЛА І ПЕРЕВІРКА** — sources actually consulted plus claims still to verify.
3. **КОНЦЕПЦІЯ ПРЕВ'Ю** — 3–7-word headline, main character or object, central visual situation, composition in the same low-poly style.

Don't generate images, animation code or detailed production prompts at this stage. Next step (offer only): the `make-2d-video` studio's three-kit can render low-poly 3D shots once there's a voiceover.
