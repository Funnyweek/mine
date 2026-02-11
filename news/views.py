from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password

from .models import News, Product, ForumTopic, ForumPost, ShopItem, Stream, User, Rule


def get_current_user(request):
    """
    Хелпер для получения текущего пользователя из сессии.
    """
    user_id = request.session.get("site_user_id")
    if user_id:
        try:
            return User.objects.get(id=user_id)
        except User.DoesNotExist:
            return None
    return None


def is_admin(request):
    """
    Проверка, является ли текущий пользователь администратором.
    """
    user = get_current_user(request)
    return user and user.is_admin


def index(request):
    """
    Главная страница майнкрафт-сервера:
    - последние новости
    - блок стримов
    """
    latest_news = News.objects.all().order_by("-created_at")
    streams = Stream.objects.all()[:6]
    current_user = get_current_user(request)
    context = {
        "latest_news": latest_news,
        "streams": streams,
        "current_user": current_user,
    }
    return render(request, "news/index.html", context)


def streams_page(request):
    """
    Страница со всеми стримами с встроенными плеерами.
    """
    streams = Stream.objects.all()
    current_user = get_current_user(request)
    host = request.get_host()
    
    # Подготавливаем стримы с embed URL
    streams_with_embed = []
    for stream in streams:
        # Вызываем метод для получения embed URL с host
        if stream.platform == "twitch":
            stream.embed_url = stream.get_embed_url(host=host)
        else:
            stream.embed_url = stream.get_embed_url()
        streams_with_embed.append(stream)
    
    context = {
        "streams": streams_with_embed,
        "current_user": current_user,
        "host": host,
    }
    return render(request, "news/streams.html", context)


def create_stream(request):
    """
    Создание нового стрима (только для админов).
    """
    if not is_admin(request):
        messages.error(request, "У вас нет прав для создания стримов.")
        return redirect("index")
    
    current_user = get_current_user(request)
    
    if request.method == "POST":
        title = request.POST.get("title")
        streamer_name = request.POST.get("streamer_name")
        platform = request.POST.get("platform")
        stream_url = request.POST.get("stream_url")
        thumbnail = request.FILES.get("thumbnail")
        is_live = request.POST.get("is_live") == "on"
        viewers_count = request.POST.get("viewers_count", 0) or 0
        
        if title and streamer_name and platform and stream_url:
            Stream.objects.create(
                title=title,
                streamer_name=streamer_name,
                platform=platform,
                stream_url=stream_url,
                thumbnail=thumbnail,
                is_live=is_live,
                viewers_count=viewers_count or 0,
            )
            messages.success(request, "Стрим успешно добавлен!")
            return redirect("streams_page")
    
    return render(request, "news/create_stream.html", {"current_user": current_user})


def edit_stream(request, id):
    """
    Редактирование стрима (только для админов).
    """
    if not is_admin(request):
        messages.error(request, "У вас нет прав для редактирования стримов.")
        return redirect("streams_page")
    
    stream = get_object_or_404(Stream, id=id)
    current_user = get_current_user(request)
    
    if request.method == "POST":
        title = request.POST.get("title")
        streamer_name = request.POST.get("streamer_name")
        platform = request.POST.get("platform")
        stream_url = request.POST.get("stream_url")
        thumbnail = request.FILES.get("thumbnail")
        is_live = request.POST.get("is_live") == "on"
        viewers_count = request.POST.get("viewers_count", 0) or 0
        
        stream.title = title
        stream.streamer_name = streamer_name
        stream.platform = platform
        stream.stream_url = stream_url
        if thumbnail:
            stream.thumbnail = thumbnail
        stream.is_live = is_live
        stream.viewers_count = viewers_count or 0
        stream.save()
        messages.success(request, "Стрим обновлён!")
        return redirect("streams_page")
    
    context = {
        "stream": stream,
        "current_user": current_user,
    }
    return render(request, "news/edit_stream.html", context)


def delete_stream(request, id):
    """
    Удаление стрима (только для админов).
    """
    if not is_admin(request):
        messages.error(request, "У вас нет прав для удаления стримов.")
        return redirect("streams_page")
    
    stream = get_object_or_404(Stream, id=id)
    stream.delete()
    messages.success(request, "Стрим удалён.")
    return redirect("streams_page")


def donate(request):
    """
    Страница доната с донат-наборами (используем Product).
    """
    products = Product.objects.all().order_by("price")
    current_user = get_current_user(request)
    context = {
        "products": products,
        "current_user": current_user,
    }
    return render(request, "news/donate.html", context)


def rules(request):
    """
    Страница с правилами сервера (из базы данных).
    """
    rules_list = Rule.objects.all()
    current_user = get_current_user(request)
    context = {
        "rules": rules_list,
        "current_user": current_user,
    }
    return render(request, "news/rules.html", context)


def create_rule(request):
    """
    Создание нового правила (только для админов).
    """
    if not is_admin(request):
        messages.error(request, "У вас нет прав для создания правил.")
        return redirect("rules")
    
    current_user = get_current_user(request)
    
    if request.method == "POST":
        title = request.POST.get("title")
        content = request.POST.get("content")
        order = request.POST.get("order", 0)
        
        if title and content:
            Rule.objects.create(
                title=title,
                content=content,
                order=order or 0,
            )
            messages.success(request, "Правило успешно создано!")
            return redirect("rules")
    
    return render(request, "news/create_rule.html", {"current_user": current_user})


def edit_rule(request, id):
    """
    Редактирование правила (только для админов).
    """
    if not is_admin(request):
        messages.error(request, "У вас нет прав для редактирования правил.")
        return redirect("rules")
    
    rule = get_object_or_404(Rule, id=id)
    current_user = get_current_user(request)
    
    if request.method == "POST":
        title = request.POST.get("title")
        content = request.POST.get("content")
        order = request.POST.get("order", 0)
        
        rule.title = title
        rule.content = content
        rule.order = order or 0
        rule.save()
        messages.success(request, "Правило обновлено!")
        return redirect("rules")
    
    context = {
        "rule": rule,
        "current_user": current_user,
    }
    return render(request, "news/edit_rule.html", context)


def delete_rule(request, id):
    """
    Удаление правила (только для админов).
    """
    if not is_admin(request):
        messages.error(request, "У вас нет прав для удаления правил.")
        return redirect("rules")
    
    rule = get_object_or_404(Rule, id=id)
    rule.delete()
    messages.success(request, "Правило удалено.")
    return redirect("rules")


def launcher(request):
    """
    Страница для скачивания лаунчера сервера.
    """
    current_user = get_current_user(request)
    return render(request, "news/launcher.html", {"current_user": current_user})


def forum(request):
    """
    Список тем форума с поиском и фильтрацией по разделам.
    """
    topics = ForumTopic.objects.all()
    search_query = request.GET.get("search", "")
    category_filter = request.GET.get("category", "")
    
    # Фильтрация по категории
    if category_filter:
        topics = topics.filter(category=category_filter)
    
    # Поиск
    if search_query:
        topics = topics.filter(
            Q(title__icontains=search_query) |
            Q(content__icontains=search_query) |
            Q(author_name__icontains=search_query)
        )
    
    # Группировка тем по категориям для отображения
    categories_data = []
    category_names = {
        "bans": "Баны",
        "complaints": "Жалобы",
        "help": "Помощь",
        "suggestions": "Предложения",
    }
    
    if category_filter:
        # Если выбран конкретный раздел, показываем только его
        filtered_topics = topics
    else:
        # Если не выбран, группируем по категориям
        for cat_key, cat_name in category_names.items():
            cat_topics = topics.filter(category=cat_key)
            if cat_topics.exists():
                categories_data.append({
                    "key": cat_key,
                    "name": cat_name,
                    "topics": cat_topics[:5],  # Показываем первые 5 тем
                    "total_count": cat_topics.count(),
                })
        filtered_topics = topics
    
    # Получаем название текущей категории для отображения
    current_category_name = category_names.get(category_filter, "") if category_filter else ""
    
    current_user = get_current_user(request)
    context = {
        "categories_data": categories_data,
        "category_names": category_names,
        "topics": filtered_topics,
        "search_query": search_query,
        "category_filter": category_filter,
        "current_category_name": current_category_name,
        "current_user": current_user,
    }
    return render(request, "news/forum.html", context)


def forum_topic_detail(request, id):
    """
    Просмотр одной темы + возможность добавить ответ.
    """
    topic = get_object_or_404(ForumTopic, id=id)

    if request.method == "POST":
        author_name = request.POST.get("author_name") or "Гость"
        content = request.POST.get("content")
        if content:
            ForumPost.objects.create(topic=topic, author_name=author_name, content=content)
            # обновится updated_at у темы
            topic.save()
        return redirect("forum_topic_detail", id=topic.id)

    posts = topic.posts.all()
    return render(
        request,
        "news/forum_topic_detail.html",
        {"topic": topic, "posts": posts},
    )


def create_topic(request):
    """
    Создание новой темы форума без авторизации (ник вводится в форме).
    """
    if request.method == "POST":
        title = request.POST.get("title")
        author_name = request.POST.get("author_name") or "Гость"
        content = request.POST.get("content")

        if title and content:
            category = request.POST.get("category", "help")
            topic = ForumTopic.objects.create(
                title=title,
                author_name=author_name,
                content=content,
                category=category,
            )
            # создаём первое сообщение как копию контента
            ForumPost.objects.create(
                topic=topic,
                author_name=author_name,
                content=content,
            )
            return redirect("forum_topic_detail", id=topic.id)

    return render(request, "news/create_topic.html")


# СТАРЫЕ ВЬЮХИ ДЛЯ УПРАВЛЕНИЯ НОВОСТЯМИ И ДОНАТ-НАБОРАМИ (оставляем для админки)


def product(request):
    products = Product.objects.all().order_by("-created_at")
    current_user = get_current_user(request)
    return render(request, "news/product.html", {"products": products, "current_user": current_user})


def product_detail(request, id):
    product = get_object_or_404(Product, id=id)
    current_user = get_current_user(request)
    context = {
        "product": product,
        "current_user": current_user,
    }
    return render(request, "news/product_detail.html", context)


def create_product(request):
    if not is_admin(request):
        messages.error(request, "У вас нет прав для создания донат-наборов.")
        return redirect("donate")
    
    if request.method == "POST":
        name = request.POST.get("name")
        price = request.POST.get("price")
        description = request.POST.get("description")
        image = request.FILES.get("image")
        Product.objects.create(
            name=name,
            price=price,
            description=description,
            image=image,
        )
        messages.success(request, "Донат-набор успешно создан!")
        return redirect("product")
    return render(request, "news/create_product.html")


def delete_product(request, id):
    if not is_admin(request):
        messages.error(request, "У вас нет прав для удаления донат-наборов.")
        return redirect("donate")
    
    product = get_object_or_404(Product, id=id)
    product.delete()
    messages.success(request, "Донат-набор удалён.")
    return redirect("product")


def edit_product(request, id):
    if not is_admin(request):
        messages.error(request, "У вас нет прав для редактирования донат-наборов.")
        return redirect("donate")
    
    product = get_object_or_404(Product, id=id)
    if request.method == "POST":
        name = request.POST.get("name")
        price = request.POST.get("price")
        description = request.POST.get("description")
        image = request.FILES.get("image")
        product.name = name
        product.price = price
        product.description = description
        # Обновляем изображение только если загружено новое
        if image:
            product.image = image
        product.save()
        messages.success(request, "Донат-набор обновлён.")
        return redirect("product_detail", id=id)
    return render(request, "news/edit_product.html", {"product": product})


def news_detail(request, id):
    news = get_object_or_404(News, id=id)
    current_user = get_current_user(request)
    context = {
        "news": news,
        "current_user": current_user,
    }
    return render(request, "news/news_detail.html", context)


def create_news(request):
    if not is_admin(request):
        messages.error(request, "У вас нет прав для создания новостей.")
        return redirect("index")
    
    if request.method == "POST":
        title = request.POST.get("title")
        content = request.POST.get("content")
        image = request.FILES.get("image")
        News.objects.create(title=title, content=content, image=image)
        messages.success(request, "Новость успешно создана!")
        return redirect("index")
    return render(request, "news/create_news.html")


def delete_news(request, id):
    if not is_admin(request):
        messages.error(request, "У вас нет прав для удаления новостей.")
        return redirect("index")
    
    news = get_object_or_404(News, id=id)
    news.delete()
    messages.success(request, "Новость удалена.")
    return redirect("index")


def edit_news(request, id):
    if not is_admin(request):
        messages.error(request, "У вас нет прав для редактирования новостей.")
        return redirect("index")
    
    news = get_object_or_404(News, id=id)
    if request.method == "POST":
        title = request.POST.get("title")
        content = request.POST.get("content")
        image = request.FILES.get("image")
        news.title = title
        news.content = content
        # Обновляем изображение только если загружено новое
        if image:
            news.image = image
        news.save()
        messages.success(request, "Новость обновлена.")
        return redirect("news_detail", id=id)
    return render(request, "news/edit_news.html", {"news": news})


def shop(request):
    """
    Страница магазина скинов и ресурсов.
    """
    category_filter = request.GET.get("category", "")
    search_query = request.GET.get("search", "")
    
    items = ShopItem.objects.all()
    
    if category_filter:
        items = items.filter(category=category_filter)
    
    if search_query:
        items = items.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    current_user = get_current_user(request)
    context = {
        "items": items,
        "category_filter": category_filter,
        "search_query": search_query,
        "current_user": current_user,
    }
    return render(request, "news/shop.html", context)


def create_shop_item(request):
    """
    Создание нового товара в магазине через форму на сайте.
    """
    if request.method == "POST":
        name = request.POST.get("name")
        category = request.POST.get("category")
        price = request.POST.get("price")
        description = request.POST.get("description")
        image = request.FILES.get("image")
        quantity = request.POST.get("quantity", 1)
        
        if name and category and price and description and image:
            ShopItem.objects.create(
                name=name,
                category=category,
                price=price,
                description=description,
                image=image,
                quantity=quantity,
            )
            return redirect("shop")
    
    return render(request, "news/create_shop_item.html")


def register(request):
    """
    Регистрация пользователя на сайте (создаёт запись в таблице news_user).
    """
    if request.method == "POST":
        username = (request.POST.get("username") or "").strip()
        email = (request.POST.get("email") or "").strip()
        password1 = request.POST.get("password1") or ""
        password2 = request.POST.get("password2") or ""

        errors = []
        if not username:
            errors.append("Укажите ник.")
        if not email:
            errors.append("Укажите email.")
        if not password1:
            errors.append("Укажите пароль.")
        if password1 != password2:
            errors.append("Пароли не совпадают.")

        if username and User.objects.filter(username=username).exists():
            errors.append("Пользователь с таким ником уже существует.")
        if email and User.objects.filter(email=email).exists():
            errors.append("Пользователь с таким email уже существует.")

        if errors:
            for e in errors:
                messages.error(request, e)
            return render(request, "news/register.html", {"username": username, "email": email})

        User.objects.create(
            username=username,
            email=email,
            password=make_password(password1),
        )
        messages.success(request, "Регистрация успешна! Теперь можно заходить на сервер.")
        return redirect("index")

    return render(request, "news/register.html")


def login(request):
    """
    Вход пользователя (проверка по таблице news_user).
    Сохраняем user_id в session.
    """
    if request.method == "POST":
        username_or_email = (request.POST.get("login") or "").strip()
        password = request.POST.get("password") or ""

        if not username_or_email or not password:
            messages.error(request, "Введите логин (ник или email) и пароль.")
            return render(request, "news/login.html", {"login_value": username_or_email})

        user = (
            User.objects.filter(username=username_or_email).first()
            or User.objects.filter(email=username_or_email).first()
        )
        if not user or not check_password(password, user.password):
            messages.error(request, "Неверный логин или пароль.")
            return render(request, "news/login.html", {"login_value": username_or_email})

        request.session["site_user_id"] = user.id
        messages.success(request, f"Вы вошли как {user.username}.")
        return redirect("index")

    return render(request, "news/login.html")


def profile(request):
    """
    Личный кабинет пользователя.
    """
    current_user = get_current_user(request)
    if not current_user:
        messages.error(request, "Войдите в аккаунт, чтобы просмотреть профиль.")
        return redirect("login")
    
    if request.method == "POST":
        # Обновление профиля
        username = (request.POST.get("username") or "").strip()
        email = (request.POST.get("email") or "").strip()
        avatar = request.FILES.get("avatar")
        
        errors = []
        if not username:
            errors.append("Укажите ник.")
        if not email:
            errors.append("Укажите email.")
        
        # Проверка уникальности (кроме текущего пользователя)
        if username and User.objects.filter(username=username).exclude(id=current_user.id).exists():
            errors.append("Пользователь с таким ником уже существует.")
        if email and User.objects.filter(email=email).exclude(id=current_user.id).exists():
            errors.append("Пользователь с таким email уже существует.")
        
        if errors:
            for e in errors:
                messages.error(request, e)
        else:
            current_user.username = username
            current_user.email = email
            if avatar:
                current_user.avatar = avatar
            current_user.save()
            messages.success(request, "Профиль обновлён!")
            return redirect("profile")
    
    context = {
        "current_user": current_user,
    }
    return render(request, "news/profile.html", context)


def logout(request):
    """
    Выход пользователя.
    """
    if "site_user_id" in request.session:
        del request.session["site_user_id"]
    messages.success(request, "Вы вышли из аккаунта.")
    return redirect("index")


from django.http import JsonResponse
import urllib.request
import json
import os


def get_client_ip(request):
    """
    Получение IP-адреса клиента из request.
    Учитывает прокси-серверы и заголовки X-Forwarded-For.
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR', '')
    return ip


def get_city_by_ip(ip_address):
    """
    Определение города по IP-адресу.
    Использует бесплатный API ip-api.com (без регистрации, до 45 запросов/минуту).
    Альтернативы: ipapi.co, geojs.io
    """
    if not ip_address or ip_address == '127.0.0.1' or ip_address.startswith('192.168.') or ip_address.startswith('10.'):
        # Локальный IP или localhost - возвращаем Алматы по умолчанию
        return 'Almaty'
    
    try:
        # Используем ip-api.com (бесплатный, без регистрации)
        url = f'http://ip-api.com/json/{ip_address}?lang=ru&fields=status,message,city,country'
        
        with urllib.request.urlopen(url, timeout=3) as response:
            data = json.loads(response.read().decode())
            
            if data.get('status') == 'success' and data.get('city'):
                return data['city']
            else:
                # Если не удалось определить, возвращаем Алматы
                return 'Almaty'
    except Exception as e:
        print(f"Ошибка определения города по IP {ip_address}: {e}")
        # В случае ошибки возвращаем Алматы по умолчанию
        return 'Almaty'


def get_weather_by_city(city_name='Almaty'):
    """
    Получение данных о погоде в указанном городе.
    Можно использовать OpenWeatherMap API или другой сервис.
    
    Для использования OpenWeatherMap API:
    1. Зарегистрируйтесь на https://openweathermap.org/api
    2. Получите бесплатный API ключ
    3. Установите переменную окружения: export WEATHER_API_KEY='ваш_ключ'
    4. Раскомментируйте код ниже и закомментируйте заглушку
    """
    try:
        # Пример с OpenWeatherMap API (нужен API ключ)
        # Раскомментируйте, если хотите использовать реальный API:
        # 
        # API_KEY = os.environ.get('WEATHER_API_KEY', '')
        # if API_KEY:
        #     url = f'http://api.openweathermap.org/data/2.5/weather?q={city_name}&appid={API_KEY}&units=metric&lang=ru'
        #     try:
        #         with urllib.request.urlopen(url, timeout=5) as response:
        #             data = json.loads(response.read().decode())
        #             return {
        #                 'temperature': int(data['main']['temp']),
        #                 'description': data['weather'][0]['description'],
        #                 'humidity': data['main']['humidity'],
        #                 'wind_speed': int(data['wind']['speed'] * 3.6),  # м/с в км/ч
        #             }
        #     except Exception as e:
        #         print(f"Ошибка запроса к API погоды: {e}")
        
        # Временная заглушка для тестирования
        # Замените это на реальный API вызов выше
        return {
            'city': city_name,
            'temperature': 15,
            'description': 'Облачно',
            'humidity': 65,
            'wind_speed': 10
        }
    except Exception as e:
        # В случае ошибки возвращаем данные с ошибкой
        print(f"Ошибка получения погоды: {e}")
        return {
            'city': city_name,
            'temperature': None,
            'description': 'Ошибка загрузки',
            'humidity': None,
            'wind_speed': None
        }


def weather_api(request):
    """
    API endpoint для получения погоды в городе пользователя.
    Определяет IP-адрес пользователя, затем город, и получает погоду для этого города.
    """
    try:
        # Получаем IP-адрес пользователя
        client_ip = get_client_ip(request)
        
        # Определяем город по IP
        city = get_city_by_ip(client_ip)
        
        # Получаем погоду для этого города
        weather_data = get_weather_by_city(city)
        
        # Добавляем информацию о городе
        weather_data['detected_city'] = city
        weather_data['city'] = city  # Для совместимости
        
        return JsonResponse(weather_data)
    except Exception as e:
        print(f"Ошибка в weather_api: {e}")
        # В случае ошибки возвращаем погоду для Алматы по умолчанию
        weather_data = get_weather_by_city('Almaty')
        weather_data['error'] = 'Не удалось определить ваш город'
        return JsonResponse(weather_data)