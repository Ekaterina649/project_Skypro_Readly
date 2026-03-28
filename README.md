# Readly

**Платформа для публикации бесплатного и платного контента**


## О проекте

Readly — платформа для публикации статей с разграничением доступа. Авторы могут публиковать как бесплатные материалы (доступны всем без регистрации), так и платные (доступны только подписчикам). Оплата подписки осуществляется разово через **Stripe**. Регистрация пользователей — по номеру телефона.

---

## Возможности

- Просмотр бесплатных статей без авторизации
- Публикация, редактирование и удаление своих статей
- Платный доступ через разовую подписку (Stripe)
- Регистрация и вход по номеру телефона + SMS-код
- JWT-аутентификация для API
- Профиль пользователя со статусом подписки
- Адаптивный интерфейс на Bootstrap 5

---

## Стек технологий

| Категория        | Технология                          |
|------------------|-------------------------------------|
| Backend          | Django                              |
| База данных      | PostgreSQL                          |
| ORM              | Django ORM                          |
| Аутентификация   | JWT (djangorestframework-simplejwt) |
| Платежи          | Stripe                              |
| Frontend         | Django Templates + Bootstrap 5      |
| Контейнеризация  | Docker + Docker Compose             |
| Тестирование     | unittest + coverage                 |


---

## Запуск проекта

### Через Docker (рекомендуется)

#### 1. Клонировать репозиторий

```bash
git clone https://github.com/Ekaterina649/project_Skypro_Readly.git
cd Readly_project
```

#### 2. Создать файл `.env`

```bash
cp .env.example .env
```

Заполните `.env`:

```env
SECRET_KEY=ваш-секретный-ключ
DEBUG=True
ALLOWED_HOSTS=localhost 127.0.0.1

POSTGRES_DB=readly_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=ваш-пароль
HOST=db
PORT=5432

STRIPE_SECRET_KEY=sk_test_...
HTMLWEB_API_KEY=ваш-ключ
```

#### 3. Запустить

```bash
docker compose up -d --build
```

Приложение доступно по адресу: **http://localhost:8000**

---

### Без Docker

```bash
python -m venv .venv
source .venv/bin/activate      # Linux/macOS
# .venv\Scripts\activate       # Windows

pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

---

## Аутентификация

Регистрация осуществляется по номеру телефона. После заполнения формы система генерирует 6-значный код подтверждения и отправляет его через сервис **htmlweb.ru**.

>  **Важно:** В тестовом режиме SMS не приходит — SMS-шлюз не подключён. Код подтверждения нужно скопировать из логов сервера:
>
> ```
> Статус: 200
> Ответ: {"id": 0, "message": "Ваш код подтверждения Readly: 123456", ...}
> ```

---

## API

Базовый URL: `http://localhost:8000/api/`

### Аутентификация

#### Получить токен

```http
POST /users/api/token/
Content-Type: application/json

{
  "phone": "+71234567890",
  "password": "your_password"
}
```

**Ответ:**
```json
{
  "access": "<access_token>",
  "refresh": "<refresh_token>"
}
```

#### Обновить токен

```http
POST /users/api/token/refresh/
Content-Type: application/json

{
  "refresh": "<refresh_token>"
}
```

Использование токена в запросах:

```http
Authorization: Bearer <access_token>
```

---

### Статьи

| Метод  | URL                          | Доступ           | Описание                          |
|--------|------------------------------|------------------|-----------------------------------|
| GET    | `/api/articles/`             | Все              | Список опубликованных статей      |
| POST   | `/api/articles/`             | Авторизован      | Создать статью                    |
| GET    | `/api/articles/<slug>/`      | Все / подписчики | Детальный просмотр статьи         |
| PUT    | `/api/articles/<slug>/`      | Автор            | Полное обновление статьи          |
| PATCH  | `/api/articles/<slug>/`      | Автор            | Частичное обновление статьи       |
| DELETE | `/api/articles/<slug>/`      | Автор            | Удалить статью                    |
| GET    | `/api/my-articles/`          | Авторизован      | Список своих статей (включая скрытые) |

> Для платных статей без активной подписки возвращается только поле `preview`.

---

### Подписка

| Метод | URL                       | Доступ      | Описание                          |
|-------|---------------------------|-------------|-----------------------------------|
| POST  | `/payments/checkout/`     | Авторизован | Создать сессию оплаты Stripe      |
| GET   | `/payments/success/`      | Авторизован | Подтверждение успешной оплаты     |
| POST  | `/payments/webhook/`      | Stripe      | Webhook для активации подписки    |

---

### Пользователи

| Метод | URL                        | Доступ      | Описание                          |
|-------|----------------------------|-------------|-----------------------------------|
| GET   | `/users/api/profile/`      | Авторизован | Данные профиля и статус подписки  |

---

## Настройка Stripe

1. Зарегистрируйтесь на [stripe.com](https://stripe.com)
2. Получите тестовые API-ключи в разделе **Developers → API keys**
3. Добавьте `STRIPE_SECRET_KEY` в `.env`
4. Для тестовых платежей используйте карту:

```
Номер: 4242 4242 4242 4242
Срок:  любой будущий
CVC:   любые 3 цифры
```

---

## Тестирование

```bash
python manage.py test
```

С измерением покрытия:

```bash
coverage run --source='blog,payments,users' manage.py test
coverage report -m
coverage html
```

Откройте `htmlcov/index.html` для просмотра детального отчёта.

Целевое покрытие — **не менее 75%**.

---

## Качество кода

Код соответствует стандарту **PEP8**. Проверка:

