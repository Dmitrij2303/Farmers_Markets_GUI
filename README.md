# Farmers Markets GUI

Учебное приложение на Python с графическим интерфейсом `Tkinter`, базой данных `SQLite`, ORM `SQLAlchemy` и архитектурой, близкой к MVC.

Приложение позволяет:
- регистрировать пользователей и входить в аккаунт;
- просматривать список фермерских рынков;
- искать рынки по `city`, `state`, `zip` и `name`;
- открывать подробную информацию о рынке;
- смотреть отзывы по рынку;
- добавлять и удалять свои отзывы.

## Технологии

- Python 3.13
- Tkinter
- SQLite
- SQLAlchemy
- argon2-cffi
- email-validator
- zxcvbn

## Структура проекта

```text
Farmers_Markets_GUI/
├── app.py
├── controllers/
├── core/
├── data/
├── models/
├── repositories/
├── scripts/
├── services/
└── views/
```

Коротко по слоям:
- `views/` отвечает за интерфейс Tkinter;
- `controllers/` обрабатывает действия пользователя;
- `services/` содержит бизнес-логику;
- `repositories/` работает с БД через SQLAlchemy;
- `models/` содержит ORM-модели;
- `scripts/` содержит вспомогательные скрипты, например импорт рынков из CSV.

## Установка

Создай виртуальное окружение и установи зависимости:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Подготовка данных

Если база пустая, импортируй рынки из CSV:

```bash
python3 -m scripts.load_markets
```

Скрипт берет данные из файла `data/farmers_markets.csv` и записывает их в SQLite-базу `data/app.db`.

## Запуск

```bash
python3 app.py
```

После запуска откроется:
- основное окно с формами авторизации, поиска рынков и работы с отзывами;
- отдельное окно `Output` для вывода результатов.

## Основные сценарии

### 1. Регистрация и вход

Заполни поля:
- `Email`
- `Register login`
- `Register password`
- при желании `First name` и `Last name`

Потом нажми `Register`.

Для входа используй:
- `Login`
- `Password`

И кнопку `Login`.

### 2. Просмотр рынков

В блоке `Markets` можно:
- нажать `List markets` для списка рынков;
- указать фильтры и нажать `Search`;
- ввести `Market id` и нажать `Show market`.

### 3. Работа с отзывами

В блоке `Reviews` можно:
- ввести `Market id` и нажать `Show reviews`;
- ввести `Market id`, `Rating`, `Text` и нажать `Add review`;
- ввести `Review id` и нажать `Delete review`.

## Важные замечания

- отзывы можно добавлять и удалять только после входа в аккаунт;
- удалить можно только свой собственный отзыв;
- сортировка рынков сейчас поддерживает `name`, `city` и `state`;
- поиск по `name` работает по вхождению подстроки;
- `city`, `state` и `zip` ищутся по точному совпадению.
