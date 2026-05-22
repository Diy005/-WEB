from django.db import models


class News(models.Model):
    # Базовая сущность новости для хранения результата парсинга и аналитики.
    title = models.CharField(max_length=512)
    content = models.TextField()
    source = models.CharField(max_length=128)
    date = models.DateTimeField()
    cluster_id = models.IntegerField(null=True, blank=True)
    category = models.CharField(max_length=64, blank=True, default="")
    url = models.URLField(blank=True, default="")

    class Meta:
        ordering = ("-date",)

    def __str__(self) -> str:
        return f"{self.source}: {self.title[:80]}"
