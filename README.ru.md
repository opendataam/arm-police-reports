# Ежедневные оперативные сводки Полиции Армении: база данных

[English](README.md) · [Հայերեն](README.hy.md) · **Русский**

Полиция Республики Армения публиковала на старом сайте [old.police.am](https://old.police.am/), в разделе
*Новости → Оперативные сводки → Статистические данные* (*Վիճակագրական տվյալներ*), ежедневную сводку оперативной
обстановки — с июня 2013 по апрель 2026 года, а с февраля по июль 2026 года — среди новостей нового сайта
[police.mia.gov.am](https://police.mia.gov.am/all-news). Каждая сводка — короткий текст на армянском языке: сколько
преступлений раскрыто за прошедшие сутки (или выходные) по видам, сколько найдено разыскиваемых и пропавших без вести,
сколько произошло дорожно-транспортных происшествий, погибших и раненых. Часть сводок публиковалась также на русском
и английском.

Репозиторий собирает все сводки, извлекает из текстов числа и строит базу данных [DuckDB](https://duckdb.org/),
ориентированную на **длинные временные ряды показателей**, с названиями и описаниями показателей на армянском,
английском и русском языках.

| | |
|---|---|
| Сводки | 3 175 на армянском (2013-06-04 … 2026-07-20), из них 3 164 ежедневных: 3 111 публикаций с old.police.am и 64 с police.mia.gov.am; 1 787 переводов на русский и 1 781 на английский |
| Наблюдения | ~76 000 значений 266 показателей (вид преступления × мера, итоги, лица, ДТП) |
| Виды преступлений | 167 видов в 19 группах, с иерархией для рядов, переживающих смену формулировок |
| Извлечение | 99,0 % чисел статистических предложений превращены в наблюдения; остальное сохранено для разбора |

## Быстрый старт

```bash
make install            # виртуальное окружение и пакет (через uv, если есть)
make download           # последняя опубликованная база, если есть релиз данных
# или собрать всё с сайта-источника:
make all INSECURE=1     # catalog, fetch, build, docs (INSECURE: сертификат old.police.am просрочен)
make lab                # тетрадки с примерами в JupyterLab (при первом запуске ставит Jupyter в .venv)
```

```sql
-- погибшие в ДТП по годам и число дней, покрытых сводками
SELECT year, value, days_covered, value_per_day
FROM v_annual_indicator WHERE indicator_code = 'rta.killed.count' ORDER BY year;

-- раскрытые кражи по месяцам во всех формулировках (кража, кража личного имущества, квартирная кража, …)
SELECT month, value, days_covered, name_ru
FROM v_crime_series_monthly WHERE series_code = 'theft' AND measure = 'solved' ORDER BY month;
```

## Документация

| | Русский | English | Հայերեն |
|---|---|---|---|
| Источник, сбор, языки | [sources](docs/ru/sources.md) | [sources](docs/en/sources.md) | [sources](docs/hy/sources.md) |
| Как числа извлекаются из текстов | [methodology](docs/ru/methodology.md) | [methodology](docs/en/methodology.md) | [methodology](docs/hy/methodology.md) |
| Схема базы, представления, примеры | [database](docs/ru/database.md) | [database](docs/en/database.md) | [database](docs/hy/database.md) |
| Показатели и виды преступлений (генерируется) | [indicators](docs/ru/indicators.md) | [indicators](docs/en/indicators.md) | [indicators](docs/hy/indicators.md) |
| Качество данных и ограничения | [data quality](docs/ru/data_quality.md) | [data quality](docs/en/data_quality.md) | [data quality](docs/hy/data_quality.md) |
| Охват по годам, проверки (генерируется) | [coverage](docs/ru/coverage.md) | [coverage](docs/en/coverage.md) | [coverage](docs/hy/coverage.md) |
| Обновление и сопровождение | [maintenance](docs/ru/maintenance.md) | [maintenance](docs/en/maintenance.md) | [maintenance](docs/hy/maintenance.md) |

Все таблицы и столбцы: [словарь данных](docs/data_dictionary.md) (на английском, генерируется из комментариев в базе).

## Тетрадки с примерами

Тетрадки Jupyter с примерами запросов, таблиц и графиков на русском, английском и армянском. Они хранятся вместе с
результатами, поэтому их можно читать прямо на GitHub; `make lab` открывает их в JupyterLab для интерактивной работы
([список тетрадок](notebooks/README.md)).

| | Русский | English | Հայերեն |
|---|---|---|---|
| База: таблицы, представления, показатели, ряды, экспорт | [01_quickstart](notebooks/ru/01_quickstart.ipynb) | [01_quickstart](notebooks/en/01_quickstart.ipynb) | [01_quickstart](notebooks/hy/01_quickstart.ipynb) |
| Виды и группы преступлений, длинные ряды, формулировки, меры | [02_crime](notebooks/ru/02_crime.ipynb) | [02_crime](notebooks/en/02_crime.ipynb) | [02_crime](notebooks/hy/02_crime.ipynb) |
| ДТП и пострадавшие, сезонность, разыскиваемые и пропавшие без вести | [03_road_traffic](notebooks/ru/03_road_traffic.ipynb) | [03_road_traffic](notebooks/en/03_road_traffic.ipynb) | [03_road_traffic](notebooks/hy/03_road_traffic.ipynb) |
| Тексты на трёх языках, поиск, два сайта-источника, охват календаря, проверки качества | [04_texts_quality](notebooks/ru/04_texts_quality.ipynb) | [04_texts_quality](notebooks/en/04_texts_quality.ipynb) | [04_texts_quality](notebooks/hy/04_texts_quality.ipynb) |

## Постеры

Постеры с инфографикой о преступлениях, раскрытых полицией: три варианта оформления на армянском, русском и
английском (A3, PNG) — [постеры](posters/README.md). Они генерируются из `src/police_reports/posters/` командой
`make posters`.

## Структура репозитория

```
src/police_reports/   пакет Python
  catalog.py            обход списков сводок (hy, ru, en) -> data/catalog/reports.json
  fetch.py              загрузка страниц сводок -> data/raw/reports/<lang>/<slug>.html.gz
  mia.py                новый сайт police.mia.gov.am (JSON API): каталог и загрузка -> data/catalog/mia_reports.json, data/raw/mia/
  parsers/              HTML списков и сводок; JSON нового сайта; предложения, разделы, периоды
  extract.py            числа из армянского текста (наблюдения)
  reference.py          группы и виды преступлений (hy/en/ru) со словарём армянских формулировок
  build.py              база DuckDB
  docs.py               генерируемая документация
  release.py            релизы данных на GitHub (pack, publish, download)
  notebooks/            ячейки тетрадок с примерами (текст на en / hy / ru, общий код)
  posters/              цифры, тексты (hy / ru / en) и оформление постеров
sql/                  schema.sql (таблицы и комментарии), views.sql, qc.sql (проверки качества)
data/catalog/         список сводок и журнал загрузки (в git)
data/raw/, data/*.duckdb  исходные страницы и база (не в git; публикуются как файлы релиза)
docs/                 документация на en / hy / ru
notebooks/            тетрадки с примерами на en / hy / ru (генерируются, хранятся с результатами)
posters/              постеры с инфографикой на hy / ru / en (генерируются: PNG, исходные страницы, цифры)
tests/                тесты (pytest)
```

## Лицензия и ссылка на источник

Исходные тексты опубликованы Полицией Республики Армения. Код репозитория открыт; при использовании данных
ссылайтесь на источники (old.police.am, police.mia.gov.am) и на этот репозиторий. Числа — оперативные данные ежедневных пресс-сводок, а не
официальная статистика преступности: прочитайте раздел [качество данных](docs/ru/data_quality.md), прежде чем делать
выводы.
