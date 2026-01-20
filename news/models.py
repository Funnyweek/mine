from django.db import models


class News(models.Model):
    """
    Старые новости можно использовать как раздел "Новости сервера".
    """

    title = models.CharField("Заголовок", max_length=255)
    content = models.TextField("Текст")
    image = models.ImageField("Изображение", upload_to="news/")
    created_at = models.DateTimeField("Создано", auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        verbose_name = "Новость сервера"
        verbose_name_plural = "Новости сервера"

    def __str__(self) -> str:
        return self.title


class Product(models.Model):
    """
    Продукты можно использовать как донат-наборы (кейсы, привилегии и т.д.).
    """

    name = models.CharField("Название донат-набора", max_length=255)
    price = models.DecimalField("Цена (₽)", max_digits=10, decimal_places=2)
    description = models.TextField("Описание")
    image = models.ImageField("Изображение", upload_to="products/")
    created_at = models.DateTimeField("Создано", auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        verbose_name = "Донат-набор"
        verbose_name_plural = "Донат-наборы"

    def __str__(self) -> str:
        return self.name


class ForumTopic(models.Model):
    """
    Тема форума: игрок создаёт новую тему, указывает ник и текст.
    """

    CATEGORY_CHOICES = [
        ("bans", "Баны"),
        ("complaints", "Жалобы"),
        ("help", "Помощь"),
        ("suggestions", "Предложения"),
    ]

    title = models.CharField("Заголовок темы", max_length=255)
    author_name = models.CharField("Ник на сервере", max_length=64)
    content = models.TextField("Текст первого сообщения")
    category = models.CharField(
        "Раздел",
        max_length=20,
        choices=CATEGORY_CHOICES,
        default="help",
    )
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    class Meta:
        ordering = ("category", "-updated_at", "-created_at")
        verbose_name = "Тема форума"
        verbose_name_plural = "Темы форума"

    def __str__(self) -> str:
        return self.title


class ForumPost(models.Model):
    """
    Ответы в теме форума.
    """

    topic = models.ForeignKey(
        ForumTopic,
        on_delete=models.CASCADE,
        related_name="posts",
        verbose_name="Тема",
    )
    author_name = models.CharField("Ник на сервере", max_length=64)
    content = models.TextField("Сообщение")
    created_at = models.DateTimeField("Создано", auto_now_add=True)

    class Meta:
        ordering = ("created_at",)
        verbose_name = "Сообщение форума"
        verbose_name_plural = "Сообщения форума"

    def __str__(self) -> str:
        return f"{self.author_name}: {self.content[:30]}"


class ShopItem(models.Model):
    """
    Магазин скинов и ресурсов для продажи игрокам.
    """

    CATEGORY_CHOICES = [
        ("skin", "Скин"),
        ("resource", "Ресурс"),
    ]

    name = models.CharField("Название", max_length=255)
    category = models.CharField(
        "Категория",
        max_length=20,
        choices=CATEGORY_CHOICES,
        default="resource",
    )
    price = models.DecimalField("Цена (₽)", max_digits=10, decimal_places=2)
    description = models.TextField("Описание")
    image = models.ImageField("Изображение", upload_to="shop/")
    quantity = models.IntegerField("Количество", default=1, help_text="Для ресурсов - количество единиц")
    created_at = models.DateTimeField("Создано", auto_now_add=True)

    class Meta:
        ordering = ("category", "-created_at")
        verbose_name = "Товар магазина"
        verbose_name_plural = "Товары магазина"

    def __str__(self) -> str:
        return f"{self.get_category_display()}: {self.name}"

class User(models.Model):
    """
    Пользователь.
    """

    username = models.CharField("Ник на сервере", max_length=64)
    # Храним НЕ сырой пароль, а хэш (make_password/check_password)
    password = models.CharField("Пароль (хэш)", max_length=128)
    email = models.EmailField("Email", max_length=255)
    avatar = models.ImageField("Аватарка", upload_to="avatars/", blank=True, null=True)
    is_admin = models.BooleanField("Администратор", default=False, help_text="Имеет права на управление контентом")
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)
    
    class Meta:
        ordering = ("-updated_at", "-created_at")
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self) -> str:
        return self.username


class Stream(models.Model):
    """
    Стримы/трансляции игроков на сервере.
    """

    title = models.CharField("Название стрима", max_length=255)
    streamer_name = models.CharField("Ник стримера", max_length=64)
    platform = models.CharField(
        "Платформа",
        max_length=20,
        choices=[
            ("twitch", "Twitch"),
            ("youtube", "YouTube"),
            ("vk", "VK Live"),
            ("other", "Другое"),
        ],
        default="twitch",
    )
    stream_url = models.URLField("Ссылка на стрим", max_length=500)
    thumbnail = models.ImageField("Превью", upload_to="streams/", blank=True, null=True)
    is_live = models.BooleanField("В эфире", default=False)
    viewers_count = models.IntegerField("Зрителей", default=0)
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    class Meta:
        ordering = ("-is_live", "-viewers_count", "-updated_at")
        verbose_name = "Стрим"
        verbose_name_plural = "Стримы"

    def __str__(self) -> str:
        return f"{self.streamer_name}: {self.title}"
    
    def get_youtube_video_id(self):
        """
        Извлечь video ID из YouTube URL.
        """
        import re
        
        if not self.stream_url:
            return None
        
        # Паттерны для разных форматов YouTube URL
        patterns = [
            r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([a-zA-Z0-9_-]{11})',
            r'youtube\.com\/watch\?.*v=([a-zA-Z0-9_-]{11})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, self.stream_url)
            if match:
                return match.group(1)
        
        return None
    
    def get_embed_url(self, host=None):
        """
        Получить URL для встраивания плеера в зависимости от платформы.
        """
        if self.platform == "youtube":
            video_id = self.get_youtube_video_id()
            if video_id:
                return f"https://www.youtube.com/embed/{video_id}?rel=0&modestbranding=1"
            # Если не удалось извлечь ID, возвращаем оригинальный URL (может быть уже embed)
            if "/embed/" in self.stream_url:
                return self.stream_url
            return None
        elif self.platform == "twitch":
            # Для Twitch используем имя канала из streamer_name
            channel_name = self.streamer_name.lower().replace(" ", "").replace("_", "")
            domain = host or "localhost"
            return f"https://player.twitch.tv/?channel={channel_name}&parent={domain}&muted=false"
        else:
            return self.stream_url


class Rule(models.Model):
    """
    Правила сервера (можно добавлять/редактировать/удалять).
    """

    title = models.CharField("Заголовок правила", max_length=255)
    content = models.TextField("Текст правила")
    order = models.IntegerField("Порядок отображения", default=0, help_text="Чем меньше число, тем выше правило в списке")
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    class Meta:
        ordering = ("order", "created_at")
        verbose_name = "Правило"
        verbose_name_plural = "Правила"

    def __str__(self) -> str:
        return self.title