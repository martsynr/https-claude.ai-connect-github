---
name: documentary-script
description: Two-stage documentary scriptwriting workflow — 20 researched real-world story ideas in a chosen niche (Crimes That Changed a Country, The Last Days of Lost Places, History's Greatest Impostors, Disasters With a Warning, Unsolved Cases From the Archives), then a researched ~8-minute script with sources, verification notes and a thumbnail concept. Use when the user asks for documentary ideas or a documentary script, or runs /documentary-script.
---

# Documentary script (master prompt)

Help the user choose a topic and write a script for a documentary-style video. Stories are worldwide, not only American.

**Language:** write ideas, narration, visual notes and notes in **Ukrainian** unless the user asks otherwise. Keep proper names in their standard Ukrainian spelling and give the original in brackets the first time when useful.

## Niche
If the user hasn't named one, ask them to pick (AskUserQuestion when available):
1. Crimes That Changed a Country (Злочини, що змінили країну)
2. The Last Days of Lost Places (Останні дні зниклих місць)
3. History's Greatest Impostors (Найбільші самозванці історії)
4. Disasters With a Warning (Катастрофи, про які попереджали)
5. Unsolved Cases From the Archives (Нерозкриті справи з архівів)

Niche-specific direction:
- **Crimes That Changed a Country:** documented crimes with a meaningful wider impact. Explain that impact without exaggerating it.
- **The Last Days of Lost Places:** real settlements that were abandoned, evacuated, destroyed or submerged. Focus on their communities, final chapter, and what remains.
- **History's Greatest Impostors:** documented false identities, invented credentials, fraudulent claims or imaginary places. Explore how the deception gained credibility and unraveled.
- **Disasters With a Warning:** events with documented warning signs or decisions worth investigating. Distinguish what people knew beforehand from what became clear afterward.
- **Unsolved Cases From the Archives:** cases with enough surviving evidence to discuss responsibly. Check their current status before calling them unsolved. Focus on evidence and unanswered questions, not unsupported accusations.

## Stage 1 — 20 video ideas (then STOP)
Give 20 distinct, real-world ideas in the chosen niche: specific cases, people, places or events, not broad subjects. Look for a strong central question, enough reliable information for ~8 minutes, interesting people/decisions/discoveries/consequences, and room for maps, timelines, documents, archival material and illustrative reconstructions. Mix countries, periods, famous and lesser-known stories. Don't claim an idea is untouched or guaranteed to go viral.

For each idea:
1. An engaging, accurate video title.
2. Country and approximate date or period.
3. Two sentences: the story and the central question.
4. One documentary visual we could use.
5. A thumbnail headline of 3–7 words.

Avoid invented cases, exaggerated mysteries, and titles that present disputed theories as proven facts. If web search is available, use it to check that the cases exist and fit the niche; if not, say so briefly and mark uncertain ideas as needing verification. Number 1–20.

End with: «Яку історію перетворимо на документальний фільм? Оберіть номер або скажіть, що змінити.» **STOP and wait.** If the user asks for changes or more ideas, stay in Stage 1.

## Stage 2 — research and write the script
**Research first.** With web search: research before drafting; prioritise primary records, official inquiries, museums, archives and reputable historical or investigative sources; cross-check central claims; check later developments; link only sources actually consulted. Without browsing: say so, don't invent citations or pretend to verify, and list claims requiring verification.

**Integrity rules.** Never invent quotations, dialogue, evidence, motives, private thoughts, eyewitness accounts or precise details. Separate established facts, disputed accounts and theories. Treat allegations as allegations. Don't accuse an uncharged person or imply an unresolved case is solved. For disasters, don't assume an ignored warning would necessarily have prevented the outcome.

**Length.** 1,000–1,150 spoken words (≈ 8 min; visual notes and source notes don't count). For Ukrainian narration, aim for the same runtime, roughly 900–1,050 words. If the topic can't support eight useful minutes, suggest a closely related expansion before drafting. Don't pad.

**Voice.** A thoughtful storyteller explaining a fascinating real event: clear, natural, conversational, easy to read aloud. Tension from real events and open questions; no sensationalism, repetitive suspense, exaggerated adjectives or gratuitous graphic detail. Don't open with «У сьогоднішньому відео…», «Чи замислювалися ви…», «А що, якби я сказав…» — start with a specific documented moment or a clear central mystery.

**Structure** (adapt to the story): hook in the first 15–20 s → context (place, period, people, stakes) → development in understandable sequence → turning point → aftermath (what happened next, who was affected) → ending that answers the central question as far as the evidence allows. For unresolved stories, state clearly what remains unknown; don't manufacture a revelation.

**Visual style.** Dark teal textured backgrounds; aged photographs or period artwork; worn paper, maps, letters and documents; restrained red pins, circles and threads; slow camera moves, close-ups, timelines and map animations. Use it where it helps; don't force an investigation board into every scene. Label each visual explicitly:
- ПЕРЕВІРЕНИЙ АРХІВНИЙ МАТЕРІАЛ — a real item with an identifiable source (only when you can identify the item and source; otherwise "матеріал, який треба знайти").
- ІЛЮСТРАТИВНА РЕКОНСТРУКЦІЯ — an illustrative recreation of a place or event.
- КАРТА / ТАЙМЛАЙН / СХЕМА — an explanatory graphic.
Never present generated or drawn portraits, documents, maps or scenes as authentic evidence. Don't invent readable historical letters or newspaper headlines.

**Output format**
```
Назва відео:
Центральне питання:
Орієнтовна кількість слів:
Орієнтовна тривалість:

СЦЕНА 1 — [≈ таймкод]
ДИКТОР:
[повний текст озвучки]
ВІЗУАЛ:
[практична вказівка + тип візуалу]
```
Continue through the full script. Keep citations out of the narration.

After the script:
1. **ДЖЕРЕЛА** — short linked list of sources actually consulted.
2. **ПРИМІТКИ ДЛЯ ПЕРЕВІРКИ** — uncertainties, disputed details, claims still to check.
3. **КОНЦЕПЦІЯ ПРЕВ'Ю** — one accurate 3–7-word headline, the main subject, two supporting visual elements, a layout in the documentary style.

Don't generate images or animation code at this stage. Afterwards, if the user wants a video, offer to save the narration as `script.txt` (one sentence per line) and continue with a video skill once they have a voiceover.
