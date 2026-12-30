from django.db import models
from django.contrib.auth import get_user_model
import uuid

class Files(models.Model):
    class Visibility(models.TextChoices):
        PUBLIC = 'public', 'Общий'
        HIDDEN = "hidden", "Скрытый"
        LINK = "link", "Доступ по ссылке"
        PRIVATE = 'private', 'Приватный'

    author = models.ForeignKey(get_user_model(), related_name="files", on_delete=models.CASCADE, blank=True, null=True)
    title = models.CharField(max_length=500, blank=False, null=False)
    file = models.FileField(upload_to="uploads/", verbose_name="Файл")
    visibility = models.CharField( max_length=20,choices=Visibility.choices,
        default=Visibility.PUBLIC,
        verbose_name="Общий доступ",)
    allowed_users = models.ManyToManyField(get_user_model(), related_name="shared_files", blank=True)
    token_url = models.UUIDField(null=True, blank=True, unique=True, editable = False, verbose_name="Токен ссылка")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.author} - {self.title} -- {self.visibility}'