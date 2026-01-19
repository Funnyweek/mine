# 📋 Пошаговая инструкция по установке

## Для локальной разработки

### Шаг 1: Клонирование репозитория
```bash
git clone git@github.com:Funnyweek/funnyweek.github.io.git
cd funnyweek.github.io
```

### Шаг 2: Создание виртуального окружения
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
```

### Шаг 3: Установка зависимостей
```bash
pip install -r requirements.txt
```

### Шаг 4: Применение миграций
```bash
python manage.py migrate
```

### Шаг 5: Создание администратора
```bash
python manage.py make_admin maxim
# Или создайте через админку Django:
python manage.py createsuperuser
```

### Шаг 6: Запуск сервера
```bash
python manage.py runserver
```

Откройте браузер: http://127.0.0.1:8000/

---

## Для production сервера

### Шаг 1: Подготовка сервера
```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Установка Python и зависимостей
sudo apt install python3 python3-pip python3-venv nginx git -y
```

### Шаг 2: Клонирование проекта
```bash
cd /var/www/
sudo git clone git@github.com:Funnyweek/funnyweek.github.io.git minecraft-portal
sudo chown -R $USER:$USER /var/www/minecraft-portal
cd minecraft-portal
```

### Шаг 3: Настройка проекта
```bash
# Используйте скрипт развертывания
./deploy.sh

# Или вручную:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py make_admin maxim
```

### Шаг 4: Настройка Gunicorn
```bash
pip install gunicorn
```

Создайте файл `/etc/systemd/system/minecraft-portal.service`:
```ini
[Unit]
Description=Minecraft Portal Gunicorn daemon
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/minecraft-portal
Environment="PATH=/var/www/minecraft-portal/venv/bin"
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
sudo systemctl daemon-reload
sudo systemctl start minecraft-portal
sudo systemctl enable minecraft-portal
```

### Шаг 5: Настройка Nginx

Создайте `/etc/nginx/sites-available/minecraft-portal`:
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

Активируйте:
```bash
sudo ln -s /etc/nginx/sites-available/minecraft-portal /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Шаг 6: Настройка SSL (опционально, но рекомендуется)

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d ваш-домен.ru
```

---

## Обновление сайта

После изменений в Git:

```bash
cd /var/www/minecraft-portal
./deploy.sh
# Или вручную:
source venv/bin/activate
git pull origin main
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart minecraft-portal
```

---

## Полезные команды

```bash
# Просмотр логов
sudo journalctl -u minecraft-portal -f

# Перезапуск сервиса
sudo systemctl restart minecraft-portal

# Проверка статуса
sudo systemctl status minecraft-portal

# Создание нового администратора
python manage.py make_admin имя_пользователя
```
