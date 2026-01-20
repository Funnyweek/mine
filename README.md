# Minecraft Server Portal

Портал для Minecraft сервера на Django с функциями новостей, форума, магазина, стримов и админ-панелью.

## 🚀 Быстрый старт

### Локальный запуск (для разработки)

1. **Клонируйте репозиторий:**
```bash
git clone git@github.com:Funnyweek/funnyweek.github.io.git
cd funnyweek.github.io
```

2. **Создайте виртуальное окружение:**
```bash
python3 -m venv venv
# или
virtualenv venv
```

3. **Активируйте виртуальное окружение:**
```bash
source venv/bin/activate  # Bash/Zsh (Linux/Mac)
# или
source venv/bin/activate.fish  # Fish shell
# или
venv\Scripts\activate  # Windows
```

4. **Установите зависимости:**
```bash
pip install -r requirements.txt
```

5. **Примените миграции:**
```bash
python manage.py migrate
```

6. **Создайте суперпользователя (опционально):**
```bash
python manage.py createsuperuser
```

7. **Запустите сервер:**
```bash
python manage.py runserver
```

Сайт будет доступен по адресу: http://127.0.0.1:8000/

---

## 📦 Развертывание на сервере через Git

### Вариант 1: Автоматическое развертывание (рекомендуется)

1. **На сервере клонируйте репозиторий:**
```bash
cd /var/www/
git clone git@github.com:Funnyweek/funnyweek.github.io.git minecraft-portal
cd minecraft-portal
```

2. **Создайте виртуальное окружение:**
```bash
python3 -m venv venv
# или
virtualenv venv
```

3. **Активируйте виртуальное окружение:**
```bash
source venv/bin/activate  # Bash/Zsh (Linux/Mac)
# или
source venv/bin/activate.fish  # Fish shell
# или
venv\Scripts\activate  # Windows
```

4. **Установите зависимости:**
```bash
pip install -r requirements.txt
```

5. **Настройте settings.py для production:**
```python
DEBUG = False
ALLOWED_HOSTS = ['ваш-домен.ru', 'IP-адрес-сервера']
```

6. **Примените миграции:**
```bash
python manage.py migrate
```

7. **Соберите статические файлы:**
```bash
python manage.py collectstatic --noinput
```

8. **Создайте администратора:**
```bash
python manage.py make_admin maxim  # или используйте createsuperuser
```

9. **Настройте веб-сервер (Nginx + Gunicorn):**

Установите Gunicorn:
```bash
pip install gunicorn
```

Создайте systemd сервис `/etc/systemd/system/minecraft-portal.service`:
```ini
[Unit]
Description=Minecraft Portal Gunicorn daemon
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/minecraft-portal
ExecStart=/var/www/minecraft-portal/venv/bin/gunicorn \
          --access-logfile - \
          --workers 3 \
          --bind unix:/var/www/minecraft-portal/minecraft-portal.sock \
          core.wsgi:application

[Install]
WantedBy=multi-user.target
```

Запустите сервис:
```bash
sudo systemctl start minecraft-portal
sudo systemctl enable minecraft-portal
```

9. **Настройте Nginx:**

Создайте конфигурацию `/etc/nginx/sites-available/minecraft-portal`:
```nginx
server {
    listen 80;
    server_name ваш-домен.ru;

    location /static/ {
        alias /var/www/minecraft-portal/staticfiles/;
    }

    location /media/ {
        alias /var/www/minecraft-portal/media/;
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/var/www/minecraft-portal/minecraft-portal.sock;
    }
}
```

Активируйте конфигурацию:
```bash
sudo ln -s /etc/nginx/sites-available/minecraft-portal /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Вариант 2: Обновление через Git (после первоначальной настройки)

Для обновления сайта на сервере:

```bash
cd /var/www/minecraft-portal
source venv/bin/activate
git pull origin main
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart minecraft-portal
```

---

## 🔧 Настройка

### Создание администратора

```bash
python manage.py make_admin maxim
```

### Настройка базы данных

По умолчанию используется SQLite. Для production рекомендуется PostgreSQL:

1. Установите PostgreSQL и psycopg2:
```bash
pip install psycopg2-binary
```

2. Обновите `settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'minecraft_portal',
        'USER': 'your_user',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

---

## 📁 Структура проекта

```
minecraft-portal/
├── core/              # Основные настройки Django
├── news/              # Приложение новостей, форума, магазина
│   ├── models.py      # Модели данных
│   ├── views.py       # Представления (логика)
│   ├── urls.py        # URL маршруты
│   └── admin.py       # Админ-панель
├── templates/         # HTML шаблоны
├── static/            # CSS, JS, изображения
├── media/             # Загруженные файлы (не в Git)
└── manage.py          # Django CLI
```

---

## 🎮 Функционал

- ✅ Новости сервера
- ✅ Форум с темами и ответами
- ✅ Магазин скинов и ресурсов
- ✅ Донат-наборы
- ✅ Правила сервера
- ✅ Стримы (YouTube, Twitch, VK Live)
- ✅ Регистрация и авторизация
- ✅ Профиль пользователя с аватаркой
- ✅ Админ-панель для управления контентом

---

## 🔐 Безопасность

Для production обязательно:

1. Измените `SECRET_KEY` в `settings.py`
2. Установите `DEBUG = False`
3. Настройте `ALLOWED_HOSTS`
4. Используйте HTTPS (SSL сертификат)
5. Настройте файрвол

---

## 📝 Лицензия

Проект для Minecraft сервера.

---

## 🆘 Поддержка

При возникновении проблем:

1. Проверьте логи: `sudo journalctl -u minecraft-portal -f`
2. Проверьте права доступа к папкам: `chmod -R 755 /var/www/minecraft-portal`
3. Убедитесь, что виртуальное окружение активировано
4. Проверьте, что все миграции применены: `python manage.py showmigrations`
