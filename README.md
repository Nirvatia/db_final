# Учебный портал — инструкция по запуску

CRUD для студентов, групп и курсов на FastAPI, SQLAlchemy, MySQL и Jinja2. FastAPI обрабатывает HTML-формы, Jinja2 рендерит страницы, CSS и JS раздаются из `static/`. Обычные пользователи могут просматривать списки. Администратор может менять записи, выдавать студенческие билеты и записывать студентов на курсы.

---

## Часть 1. Запуск на Windows (локально)

Все команды выполняются из папки проекта в PowerShell. Проверено на Python 3.15 и MySQL 8.4.

### Шаг 1. Подготовить окружение Python

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

### Шаг 2. Придумать пароль для пользователя БД

Приложение подключается к MySQL не под root, а под отдельным пользователем `students_app`. Ему нужен пароль — придумайте его сами или сгенерируйте случайный:

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(24))"
```

Скопируйте вывод. Это значение понадобится дважды: в SQL-команде ниже и в `.env` (шаг 3). В примерах ниже он обозначен как `ВАШ_ПАРОЛЬ_БД`.

### Шаг 3. Создать базу и пользователя в MySQL

Подключитесь к MySQL под администратором СУБД (например, через `mysql -u root -p` или MySQL Workbench) и выполните, подставив свой пароль вместо `ВАШ_ПАРОЛЬ_БД`:

```sql
CREATE DATABASE students_orm_app CHARACTER SET utf8mb4;
CREATE USER 'students_app'@'127.0.0.1' IDENTIFIED BY 'ВАШ_ПАРОЛЬ_БД';
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, REFERENCES
    ON students_orm_app.* TO 'students_app'@'127.0.0.1';
```

### Шаг 4. Заполнить `.env`

Откройте `.env` и укажите три параметра.

**`DATABASE_URL`** — строка подключения. Шаблон:

```
mysql+pymysql://students_app:ПАРОЛЬ@127.0.0.1:3306/students_orm_app
```

Если в пароле есть символы `@`, `/`, `:`, `#`, `%` и подобные, их нужно закодировать, иначе SQLAlchemy неправильно разберёт строку. Закодируйте пароль через Python:

```powershell
.\.venv\Scripts\python.exe -c "from urllib.parse import quote_plus; print(quote_plus('ВАШ_ПАРОЛЬ_БД'))"
```

Подставьте **вывод** этой команды в `DATABASE_URL`. Пример: пароль `my@pass/123` превратится в `my%40pass%2F123`, и строка будет выглядеть так:

```
DATABASE_URL=mysql+pymysql://students_app:my%40pass%2F123@127.0.0.1:3306/students_orm_app
```

**`SESSION_SECRET`** — случайная строка, которой подписываются cookie-сессии. Сгенерируйте её:

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
```

Скопируйте вывод в `.env`:

```
SESSION_SECRET=вставьте_сюда_полученную_строку
```

**`COOKIE_SECURE`** — для локального запуска по HTTP оставьте `false` (значение из `.env.example`).

### Шаг 5. Создать таблицы и администратора

```powershell
.\.venv\Scripts\python.exe -m models
.\.venv\Scripts\python.exe -m create_admin admin
```

`python -m models` создаёт отсутствующие таблицы в указанной базе. `create_admin` создаёт учётную запись администратора; пароль он выведет в консоль — сохраните его.

### Шаг 6. Запустить приложение

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Откройте [http://127.0.0.1:8000](http://127.0.0.1:8000/) и войдите под администратором.

Если окружение, таблицы и учётная запись уже подготовлены, достаточно этой последней команды. На подготовленном ПК пароль локального демо лежит в `.local-login.txt` (файл исключён из Git).

---

## Часть 2. Деплой на Linux

Понадобятся Python, MySQL, SSH-доступ, поддомен и работающий Nginx или Caddy. Поддомен должен указывать на сервер.

### Шаг 1. Разместить проект

Скопируйте файлы по SCP или клонируйте репозиторий в `/opt/students-portal`:

```bash
sudo mkdir -p /opt/students-portal
sudo chown "$USER" /opt/students-portal
# затем scp/rsync/git clone в эту папку
cd /opt/students-portal
```

### Шаг 2. Подготовить окружение Python

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
```

### Шаг 3. Создать отдельную базу и пользователя MySQL

Как и локально, но со своим паролем. Сгенерируйте его:

```bash
.venv/bin/python -c "import secrets; print(secrets.token_urlsafe(24))"
```

И выполните в MySQL под администратором СУБД:

```sql
CREATE DATABASE students_orm_app CHARACTER SET utf8mb4;
CREATE USER 'students_app'@'127.0.0.1' IDENTIFIED BY 'ВАШ_ПАРОЛЬ_БД';
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, REFERENCES
    ON students_orm_app.* TO 'students_app'@'127.0.0.1';
```

### Шаг 4. Заполнить серверный `.env`

`DATABASE_URL` собирается по тому же шаблону, что и локально, — вы просто подставляете серверные имя пользователя, пароль и базу:

```
DATABASE_URL=mysql+pymysql://students_app:ПАРОЛЬ@127.0.0.1:3306/students_orm_app
```

Пароль со спецсимволами закодируйте так же, как на Windows, только через серверный Python:

```bash
.venv/bin/python -c "from urllib.parse import quote_plus; print(quote_plus('ВАШ_ПАРОЛЬ_БД'))"
```

`SESSION_SECRET` сгенерируйте заново (не копируйте локальный):

```bash
.venv/bin/python -c "import secrets; print(secrets.token_hex(32))"
```

`COOKIE_SECURE` на сервере установите в `true` — приложение будет работать по HTTPS.

Ограничьте доступ к файлу:

```bash
chmod 600 .env
```

Владелец `.env` и файлов проекта должен совпадать с пользователем, под которым будет работать сервис (см. шаг 6).

### Шаг 5. Создать таблицы и администратора

```bash
.venv/bin/python -m models
.venv/bin/python -m create_admin admin
```

Пароль администратора выведется в консоль — сохраните его.

### Шаг 6. Создать пользователя Linux для сервиса

Приложение не должно работать под root. Создайте отдельного пользователя и отдайте ему файлы проекта:

```bash
sudo useradd --system --home /opt/students-portal --shell /usr/sbin/nologin students-web
sudo chown -R students-web:students-web /opt/students-portal
```

### Шаг 7. Создать systemd-сервис

Создайте файл `/etc/systemd/system/students-portal.service`:

```bash
sudo nano /etc/systemd/system/students-portal.service
```

С содержимым:

```ini
[Unit]
Description=Students Portal
After=network.target

[Service]
User=students-web
WorkingDirectory=/opt/students-portal
ExecStart=/opt/students-portal/.venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Здесь `ExecStart` — это и есть команда запуска приложения. `--host 127.0.0.1` означает, что Uvicorn слушает только локально; наружу его выставит Nginx или Caddy. Порт `8000` должен совпадать с тем, на который будет проксировать веб-сервер.

Прежде чем запускать через systemd, проверьте, что команда вообще работает. Выполните её вручную из папки проекта (под тем же пользователем, что и сервис, либо просто убедитесь, что ошибок нет):

```bash
cd /opt/students-portal
sudo -u students-web .venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Если приложение стартовало — остановите его через Ctrl+C и переходите к systemd.

### Шаг 8. Запустить сервис

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now students-portal
sudo systemctl status students-portal
```

`enable --now` включает автозапуск при загрузке и сразу стартует сервис. `status` должен показать `active (running)`.

### Шаг 9. Настроить обратный прокси

**Caddy.** Добавьте в Caddyfile блок:

```caddyfile
students.example.com {
    reverse_proxy 127.0.0.1:8000
}
```

Затем перезагрузите Caddy (`sudo systemctl reload caddy`).

**Nginx.** Если на сервере уже настроен HTTPS, добавьте поддомен к существующей конфигурации и проксируйте запросы на `127.0.0.1:8000`:

```nginx
server {
    listen 443 ssl;
    server_name students.example.com;

    # ... существующие ssl_* директивы ...

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Затем `sudo nginx -t && sudo systemctl reload nginx`.

### Шаг 10. Проверить

Откройте поддомен по HTTPS, войдите под администратором и проверьте добавление, изменение и удаление демонстрационной записи.

---

## Обновление и эксплуатация

Скачайте новую версию кода, при изменении `requirements.txt` обновите зависимости:

```bash
.venv/bin/python -m pip install -r requirements.txt
```

Перезапустите сервис:

```bash
sudo systemctl restart students-portal
```

Логи:

```bash
sudo journalctl -u students-portal -n 50
```

Для публичного учебного демо используйте вымышленные данные. Кто сможет их читать, определяет конфигурация доступа на прокси и учётные записи в приложении.