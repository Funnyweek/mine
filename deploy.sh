#!/bin/bash

# Скрипт для автоматического развертывания/обновления сайта

set -e  # Остановка при ошибке

echo "🚀 Начало развертывания Minecraft Portal..."

# Цвета для вывода
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Проверка, что мы в правильной директории
if [ ! -f "manage.py" ]; then
    echo -e "${RED}❌ Ошибка: manage.py не найден. Убедитесь, что вы в корне проекта.${NC}"
    exit 1
fi

# Активация виртуального окружения
if [ -d "venv" ]; then
    echo -e "${YELLOW}📦 Активация виртуального окружения...${NC}"
    source venv/bin/activate
else
    echo -e "${YELLOW}📦 Создание виртуального окружения...${NC}"
    python3 -m venv venv
    source venv/bin/activate
    echo -e "${YELLOW}📦 Установка зависимостей...${NC}"
    pip install -r requirements.txt
fi

# Обновление из Git (если это обновление)
if [ -d ".git" ]; then
    echo -e "${YELLOW}🔄 Обновление из Git...${NC}"
    git pull origin main || echo "⚠️  Git pull пропущен (возможно, это первый запуск)"
fi

# Применение миграций
echo -e "${YELLOW}🗄️  Применение миграций...${NC}"
python manage.py migrate

# Сбор статических файлов
echo -e "${YELLOW}📁 Сбор статических файлов...${NC}"
python manage.py collectstatic --noinput || echo "⚠️  collectstatic пропущен"

# Создание директорий для media
echo -e "${YELLOW}📁 Создание директорий для media...${NC}"
mkdir -p media/avatars media/streams media/news media/products media/shop

# Проверка прав доступа
echo -e "${YELLOW}🔐 Проверка прав доступа...${NC}"
chmod -R 755 media/ static/ 2>/dev/null || true

echo -e "${GREEN}✅ Развертывание завершено!${NC}"
echo ""
echo "Для запуска сервера разработки:"
echo "  python manage.py runserver"
echo ""
echo "Для запуска через Gunicorn:"
echo "  gunicorn core.wsgi:application --bind 0.0.0.0:8000"
echo ""
echo "Для перезапуска systemd сервиса:"
echo "  sudo systemctl restart minecraft-portal"
