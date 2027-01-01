# maniya-epg

XMLTV-программа передач (EPG) для плейлистов Maniya Online.

- `epg.xml.gz` — актуальная программа (gzip XMLTV, каналы `chNNN`)
- обновляется автоматически раз в сутки через GitHub Actions (`.github/workflows/update-epg.yml`)
- источник задаётся секретом репозитория `EPG_URL` (в публичный репозиторий не попадает)

Прямая ссылка для `url-tvg` в плейлисте:

```
https://raw.githubusercontent.com/dorofeev200/maniya-epg/main/epg.xml.gz
```

## Ручное обновление

`Actions` → `Update EPG` → `Run workflow`, либо локально:

```sh
EPG_URL=https://example/epg.xml.gz python3 scripts/update_epg.py
```

Скрипт скачивает файл, проверяет, что это валидный gzip-XMLTV с достаточным числом
каналов, и заменяет `epg.xml.gz` только при успешной проверке. История в `main`
хранится в один коммит, чтобы репозиторий не разрастался.
