from django.contrib import admin

from .models import News


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ("title", "source", "date", "cluster_id", "category", "url")
    search_fields = ("title", "content", "source", "category")
    list_filter = ("source", "category", "cluster_id")
