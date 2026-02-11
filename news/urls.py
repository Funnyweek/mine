from django.urls import path

from .views import (
    index,
    donate,
    rules,
    create_rule,
    edit_rule,
    delete_rule,
    streams_page,
    create_stream,
    edit_stream,
    delete_stream,
    launcher,
    forum,
    forum_topic_detail,
    create_topic,
    shop,
    create_shop_item,
    register,
    login,
    logout,
    profile,
    product,
    product_detail,
    create_product,
    delete_product,
    edit_product,
    news_detail,
    create_news,
    delete_news,
    edit_news,
    weather_api,
)

urlpatterns = [
    # Главная майнкрафт-сервера
    path("", index, name="index"),

    # Донат, правила, магазин и лаунчер
    path("donate/", donate, name="donate"),
    path("rules/", rules, name="rules"),
    path("rules/create/", create_rule, name="create_rule"),
    path("rules/<int:id>/edit/", edit_rule, name="edit_rule"),
    path("rules/<int:id>/delete/", delete_rule, name="delete_rule"),
    path("shop/", shop, name="shop"),
    path("shop/create/", create_shop_item, name="create_shop_item"),
    path("launcher/", launcher, name="launcher"),
    
    # Стримы
    path("streams/", streams_page, name="streams_page"),
    path("streams/create/", create_stream, name="create_stream"),
    path("streams/<int:id>/edit/", edit_stream, name="edit_stream"),
    path("streams/<int:id>/delete/", delete_stream, name="delete_stream"),

    # Форум
    path("forum/", forum, name="forum"),
    path("forum/create/", create_topic, name="create_topic"),
    path("forum/topic/<int:id>/", forum_topic_detail, name="forum_topic_detail"),

    # Регистрация и авторизация
    path("register/", register, name="register"),
    path("login/", login, name="login"),
    path("logout/", logout, name="logout"),
    path("profile/", profile, name="profile"),

    # Старые разделы новостей и продуктов (можно использовать как управление контентом)
    path("products/", product, name="product"),
    path("products/<int:id>/", product_detail, name="product_detail"),
    path("create_product/", create_product, name="create_product"),
    path("delete_product/<int:id>/", delete_product, name="delete_product"),
    path("edit_product/<int:id>/", edit_product, name="edit_product"),
    path("news/<int:id>/", news_detail, name="news_detail"),
    path("create_news/", create_news, name="create_news"),
    path("delete_news/<int:id>/", delete_news, name="delete_news"),
    path("edit_news/<int:id>/", edit_news, name="edit_news"),


    path("api/weather/", weather_api, name="weather_api"),
]
