# Сопровождение

[English](../en/maintenance.md) · [Հայերեն](../hy/maintenance.md) · [Русский](../ru/maintenance.md)

## Установка

Python 3.10+.

```bash
make install        # создаёт .venv (через uv, если есть) и ставит пакет с dev-зависимостями
make install EXTRAS=dev,notebook   # ещё и JupyterLab, pandas, matplotlib (`make lab` делает это при первом запуске)
make help           # все цели
```

## Обновление данных

```bash
make update SOURCE=mia   # только новый сайт: лента новостей (первые 3 страницы) + поиск -> fetch -> build -> docs
make update INSECURE=1   # оба сайта: первые 3 страницы списка (новые сводки) -> fetch -> build -> docs
make all INSECURE=1      # полный обход всех страниц списков обоих сайтов -> fetch -> build -> docs
```

`INSECURE=1` (или `--insecure`, или `POLICE_REPORTS_INSECURE=1`) отключает проверку TLS — это нужно, пока
сертификат old.police.am просрочен (см. [источник](sources.md)). Без этого флага сборщик проверяет сертификаты.

`SOURCE=mia` (в CLI: `--source mia`) читает только новый сайт police.mia.gov.am, `SOURCE=old` — только old.police.am;
без него читаются оба. Старый сайт не обновляется с апреля 2026 года, поэтому обычное обновление —
`make update SOURCE=mia`; `INSECURE` ему не нужен и на новый сайт никогда не действует. Последняя сводка на новом
сайте вышла 2026-07-20: если сводки вернутся под другим заголовком, измените `MIA_TITLE_MARK` и `MIA_SEARCH_QUERY` в
`src/police_reports/config.py`.

Загружаются только недостающие страницы; `fetch --force` загружает всё заново. `build` всегда пересобирает базу из
исходных страниц (около 20 секунд) в `data/police_reports.building.duckdb` и заменяет базу только после успешного
завершения.

Команды CLI (`python -m police_reports <команда>`): `catalog`, `fetch`, `build`, `docs`, `notebooks`, `posters`, `all`, `pack`,
`release`, `download`.

## Улучшение извлечения

1. Соберите базу и посмотрите, что не распознано:
   ```sql
   SELECT * FROM qc_unparsed_top LIMIT 50;
   SELECT alias_hy, crime_code, n_used FROM dim_crime_alias WHERE match_kind = 'keyword' ORDER BY n_used DESC;
   ```
2. Добавьте шаблон к существующему виду в `src/police_reports/reference.py` или новый вид с названиями на армянском,
   английском и русском (`T(code, parent, group, hy, en, ru, *patterns)`). Шаблон должен совпадать со всей очищенной
   фразой; внутри формулировки используйте `W` (не пересекает запятую и союз), а `WC` — только между двумя
   фиксированными словами.
3. `make build test docs`; проверьте, что `unparsed_share` не вырос, а новая формулировка появилась в
   `dim_crime_alias`.

Правила самого извлечения (новые формы предложений) — в `src/police_reports/extract.py`; сначала добавьте тест с
этим предложением в `tests/test_extract.py`.

## Тесты и линтер

```bash
make test     # парсеры, извлечение на реальных предложениях, проверки базы (пропускаются без базы), документация
make lint     # ruff
```

Тесты документации проверяют, что каждый документ есть на английском, армянском и русском и что относительные ссылки
работают.

## Генерируемые файлы

`make docs` пересоздаёт `docs/data_dictionary.md` (из комментариев в базе) и `docs/<lang>/indicators.md`,
`docs/<lang>/coverage.md`. Комментарии к таблицам и столбцам правятся в `sql/schema.sql`, `sql/views.sql`,
`sql/qc.sql`; названия видов и показателей — в `reference.py`.

`make notebooks` пересоздаёт [тетрадки с примерами](../../notebooks/README.md) `notebooks/<lang>/*.ipynb` и
`notebooks/README.md` из `src/police_reports/notebooks/` (по модулю на тетрадку: текст ячеек на трёх языках, код общий
для всех) и выполняет их на `data/police_reports.duckdb`, поэтому файлы в git содержат таблицы и графики. Это занимает
около полминуты; запускайте после `make build`.

`make posters` пересоздаёт [постеры](../../posters/README.md): страницы `posters/html/<design>-<lang>.html`, файлы PNG
`posters/<design>-<lang>.png` и `posters/README.md` — из `src/police_reports/posters/` и цифр, сохранённых в
`posters/data.json`. Нужны Chrome или Chromium (`POLICE_REPORTS_CHROME=<путь>` задаёт программу) и доступ к
Google Fonts. `make posters POSTER_FLAGS=--from-db` сначала читает цифры из базы; тексты постеров ссылаются на цифры,
поэтому команда останавливается, если одна из них больше не совпадает с данными, — тогда обновите `texts.py`.
`POSTER_FLAGS=--no-render` записывает только страницы. `POSTER_FLAGS=--print` дополнительно записывает файлы для
печати в `posters/print/`: векторный PDF формата A3, PDF с вылетами 3 мм с каждой стороны (`-bleed.pdf`, для
типографии, которая обрезает лист) и PNG 300 dpi.

`make lab` открывает тетрадки в JupyterLab для интерактивной работы: `make lab NB=notebooks/ru/02_crime.ipynb`
открывает одну тетрадку, `LAB_FLAGS=--no-browser` передаёт параметры JupyterLab. JupyterLab сохраняет то, что вы
запускаете, в файлы `.ipynb`; `make notebooks` возвращает их в сгенерированное состояние, поэтому постоянные правки
вносятся в исходные модули. Тесты тетрадок проверяют, что файлы соответствуют исходникам, и — если установлены база и
Jupyter — выполняют английские тетрадки.

## Релизы данных

База и исходные страницы не хранятся в git (`data/catalog/` хранится). Снимки публикуются как релизы GitHub
`data-YYYY-MM-DD` с файлами `police_reports.duckdb.xz`, `police_reports-parquet.zip`, `police_reports-raw.tar.xz` и
`SHA256SUMS`:

```bash
make pack        # собрать файлы в data/release/<tag>/ (только локально)
make release     # собрать и опубликовать через `gh release create` (нужно чистое, отправленное в remote дерево)
make download    # скачать и проверить последнюю базу в data/
```

## Структура `data/`

```
data/catalog/reports.json      список сводок на всех языках (в git)
data/catalog/fetched.json      журнал загрузки: статус, размер, SHA-256, время (в git)
data/catalog/mia_reports.json  сводки нового сайта, все языки (в git)
data/catalog/mia_fetched.json  журнал загрузки нового сайта (в git)
data/raw/list/<lang>/          страницы списков (gzip)
data/raw/reports/<lang>/       страницы сводок (gzip)
data/raw/mia/list/, search/    ответы ленты новостей и поиска нового сайта, JSON (gzip)
data/raw/mia/articles/<lang>/  статьи нового сайта, JSON (gzip)
data/police_reports.duckdb     база данных
data/release/                  файлы релиза
```
