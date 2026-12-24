# notify-manager — пуш менеджерам про нові заявки й відгуки

Хмарна функція Google Cloud (Cloud Run functions). Коли в Firestore з'являється документ `orders/*` або `reviews/*`,
надсилає пуш усім менеджерам (`managers/{uid}` → токени `users/{uid}.mgrPush` і `.push`).
Сповіщення показується на екрані телефону зі звуком, навіть коли застосунок закрито; натискання відкриває «Заявки клієнтів».

## Розгорнуто (18.12.2026)
Проєкт **mais-2a69b**, база Firestore `(default)` у **europe-central2**. Дві функції з одним кодом:
`notify-manager` (тригер `orders/{id}`) і `notify-manager-reviews` (тригер `reviews/{id}`).
Консольний майстер тригера не показував пряму подію `document.v1.created` (лише Audit Logs — не підходять),
тому розгортали з **Cloud Shell** (значок `>_` у консолі) з папки з `index.js` і `package.json`:

```bash
gcloud config set project mais-2a69b
gcloud functions deploy notify-manager --gen2 --region=europe-central2 --runtime=nodejs22 --source=. --entry-point=notifyManager --no-allow-unauthenticated --trigger-location=europe-central2 --trigger-event-filters="type=google.cloud.firestore.document.v1.created" --trigger-event-filters="database=(default)" --trigger-event-filters-path-pattern="document=orders/{id}"
gcloud functions deploy notify-manager-reviews --gen2 --region=europe-central2 --runtime=nodejs22 --source=. --entry-point=notifyManager --no-allow-unauthenticated --trigger-location=europe-central2 --trigger-event-filters="type=google.cloud.firestore.document.v1.created" --trigger-event-filters="database=(default)" --trigger-event-filters-path-pattern="document=reviews/{id}"
```
**Переписка (19.12.2026):** третя функція з тим самим кодом — `notify-chat` (тригер `threads/{id}/msgs/{mid}`):
відповідь менеджера → пуш клієнту (його токени `users/{uid}.push`), повідомлення клієнта → пуш менеджерам.
```bash
gcloud functions deploy notify-chat --gen2 --region=europe-central2 --runtime=nodejs22 --source=. --entry-point=notifyManager --no-allow-unauthenticated --trigger-location=europe-central2 --trigger-event-filters="type=google.cloud.firestore.document.v1.created" --trigger-event-filters="database=(default)" --trigger-event-filters-path-pattern="document=threads/{id}/msgs/{mid}"
```
**Розсилка (24.12.2026):** четверта функція `notify-broadcast` (тригер `broadcasts/{id}`) — менеджер у застосунку: Заявки клієнтів → «Розсилка».
```bash
gcloud functions deploy notify-broadcast --gen2 --region=europe-central2 --runtime=nodejs22 --source=. --entry-point=notifyManager --no-allow-unauthenticated --trigger-location=europe-central2 --trigger-event-filters="type=google.cloud.firestore.document.v1.created" --trigger-event-filters="database=(default)" --trigger-event-filters-path-pattern="document=broadcasts/{id}" --timeout=300s
```
Після зміни index.js оновіть усі функції (код спільний).

Оновлення коду — ті самі команди повторно. Журнал: `gcloud functions logs read notify-manager --region=europe-central2 --limit=20`.

Перевірка: менеджер у застосунку → Профіль → «Заявки клієнтів» → «Увімкнути» (дозволити сповіщення);
закрити застосунок і з іншого телефону надіслати заявку. Журнал — Cloud Run → notify-manager → Logs
(рядок «orders-…: надіслано N/M»).

Вартість: у межах безкоштовного ліміту (2 млн викликів на місяць).
