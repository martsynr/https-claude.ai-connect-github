# Maister для Google Play (Trusted Web Activity)

Android-застосунок — обгортка над сайтом https://maister.mais-seeds.com/ (Bubblewrap / TWA).
Пакет: `com.maisseeds.maister`.

## Оновлення
* Зміни сайту (екрани, тексти, гібриди) **не потребують** нової версії в Play — користувачі отримують їх одразу.
* Нова версія в Play потрібна лише при зміні назви, іконки, кольорів чи вимозі Google оновити targetSdk:
  1. Збільшити `appVersionCode` (+1) і `appVersionName` у `twa-manifest.json`.
  2. Покласти поруч `maister-upload.keystore` (ключ зберігається окремо, НЕ в репозиторії).
  3. `bubblewrap update` → `bubblewrap build` (паролі: змінні `BUBBLEWRAP_KEYSTORE_PASSWORD`, `BUBBLEWRAP_KEY_PASSWORD`).
  4. Завантажити `app-release-bundle.aab` у Play Console → Production → Create new release.

## Перевірка домену
`mobile-app/.well-known/assetlinks.json` має містити SHA-256 ключа завантаження і ключа підпису Google Play
(Play Console → Test and release → App integrity → App signing).
