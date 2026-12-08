# Лист адміністратору сервера mais-seeds.com

**Тема:** mais-seeds.com — налаштування PHP/OPcache і перехід на PHP 8.3

Добрий день!

Прошу внести зміни на сервері сайту mais-seeds.com (`/var/www/maisseeds/mais-seeds.com`, Apache + PHP-FPM 7.4.33, Linux 7.0.0-43-generic).

## Етап 1. Зараз, на PHP 7.4 (5 хвилин, без ризику)

Дані зі «Стану сайту» WordPress:
- OPcache: 128 МБ з 128 МБ зайнято, інтерновані рядки 100% (6 МБ), частка влучань **89,8%** (норма 99%+);
- `memory_limit = 96M`.

Прошу в `/etc/php/7.4/fpm/conf.d/99-mais.ini` (або в `php.ini` для FPM) встановити:

```ini
opcache.enable = 1
opcache.memory_consumption = 256
opcache.interned_strings_buffer = 32
opcache.max_accelerated_files = 20000
opcache.revalidate_freq = 60
opcache.validate_timestamps = 1
memory_limit = 256M
```

Якщо `memory_limit` задано в пулі (`/etc/php/7.4/fpm/pool.d/*.conf`, рядок `php_admin_value[memory_limit]`), змініть його там на `256M`.

Потім виконайте `systemctl restart php7.4-fpm`.

## Етап 2. Перехід на PHP 8.3 (після бекапу)

PHP 7.4 не отримує оновлень безпеки з листопада 2022 року. PHP 8.2 підтримується лише до 31.12.2026, тому переходимо одразу на 8.3.

1. Зробіть повний бекап файлів сайту й бази даних.
2. Встановіть PHP 8.3-FPM з розширеннями:
   ```bash
   apt install php8.3-fpm php8.3-mysql php8.3-curl php8.3-gd php8.3-intl php8.3-mbstring php8.3-xml php8.3-zip php8.3-imagick php8.3-opcache php8.3-bcmath php8.3-soap
   ```
3. Скопіюйте пул сайту з `/etc/php/7.4/fpm/pool.d/` у `/etc/php/8.3/fpm/pool.d/`, вказавши в ньому новий сокет `/run/php/php8.3-fpm.sock`.
4. Додайте ті самі налаштування з етапу 1 у `/etc/php/8.3/fpm/conf.d/99-mais.ini`. Також перенесіть `upload_max_filesize = 256M`, `post_max_size = 256M`, `max_input_vars = 10000`, `max_execution_time = 600`.
5. У віртуальному хості Apache замініть сокет `php7.4-fpm.sock` на `php8.3-fpm.sock`, потім виконайте `systemctl reload apache2`.
6. PHP 7.4 поки не видаляйте: якщо щось піде не так, можна швидко повернути сокет назад.

Перед перемиканням попереджу, бо ми спершу підготуємо код теми й плагіни.

## Етап 3 (бажано)

- HSTS: зараз `max-age=300`. Якщо весь сайт стабільно працює на HTTPS, встановіть `Strict-Transport-Security: max-age=31536000`.

Дякую!
