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
make update INSECURE=1   # первые 3 страницы списка (новые сводки) -> fetch -> build -> docs
make all INSECURE=1      # полный обход всех страниц списка -> fetch -> build -> docs
```

`INSECURE=1` (или `--insecure`, или `POLICE_REPORTS_INSECURE=1`) отключает проверку TLS — это нужно, пока
сертификат old.police.am просрочен (см. [источник](sources.md)). Без этого флага сборщик проверяет сертификаты.

Загружаются только недостающие страницы; `fetch --force` загружает всё заново. `build` всегда пересобирает базу из
исходных страниц (около 20 секунд) в `data/police_reports.building.duckdb` и заменяет базу только после успешного
завершения.

Команды CLI (`python -m police_reports <команда>`): `catalog`, `fetch`, `build`, `docs`, `notebooks`, `all`, `pack`,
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
data/raw/list/<lang>/          страницы списков (gzip)
data/raw/reports/<lang>/       страницы сводок (gzip)
data/police_reports.duckdb     база данных
data/release/                  файлы релиза
```
