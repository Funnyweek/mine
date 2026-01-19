from django.contrib import admin

from .models import ForumPost, ForumTopic, News, Product, Rule, ShopItem, Stream, User


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ("title", "created_at")
    list_filter = ("created_at",)
    search_fields = ("title", "content")
    ordering = ("-created_at",)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "created_at")
    list_filter = ("created_at",)
    search_fields = ("name", "description")
    ordering = ("-created_at",)


@admin.register(ForumTopic)
class ForumTopicAdmin(admin.ModelAdmin):
    list_display = ("title", "author_name", "created_at", "updated_at")
    list_filter = ("created_at", "updated_at")
    search_fields = ("title", "author_name", "content")
    ordering = ("-updated_at", "-created_at")


@admin.register(ForumPost)
class ForumPostAdmin(admin.ModelAdmin):
    list_display = ("topic", "author_name", "created_at")
    list_filter = ("created_at",)
    search_fields = ("author_name", "content", "topic__title")
    ordering = ("-created_at",)


@admin.register(ShopItem)
class ShopItemAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "quantity", "created_at")
    list_filter = ("category", "created_at")
    search_fields = ("name", "description")
    ordering = ("category", "-created_at")


@admin.register(Stream)
class StreamAdmin(admin.ModelAdmin):
    list_display = ("title", "streamer_name", "platform", "is_live", "viewers_count", "updated_at")
    list_filter = ("platform", "is_live", "created_at")
    search_fields = ("title", "streamer_name")
    ordering = ("-is_live", "-viewers_count", "-updated_at")


@admin.register(Rule)
class RuleAdmin(admin.ModelAdmin):
    list_display = ("title", "order", "created_at", "updated_at")
    list_filter = ("created_at", "updated_at")
    search_fields = ("title", "content")
    ordering = ("order", "created_at")


@admin.register(User)
class SiteUserAdmin(admin.ModelAdmin):
    list_display = ("username", "email", "is_admin", "created_at", "updated_at")
    list_filter = ("is_admin", "created_at", "updated_at")
    search_fields = ("username", "email")
    ordering = ("-updated_at", "-created_at")
    list_editable = ("is_admin",)