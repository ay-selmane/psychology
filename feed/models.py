from django.db import models
from django.conf import settings
from django.utils.text import slugify
import uuid


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class Post(models.Model):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='posts',
        limit_choices_to={'role': 'psychologist'},
    )
    title = models.CharField(max_length=200)
    content = models.TextField(help_text='Supports plain text. Links will be auto-linked.')
    image = models.ImageField(upload_to='posts/', blank=True, null=True)
    tags = models.ManyToManyField(Tag, blank=True, related_name='posts')
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Post'
        verbose_name_plural = 'Posts'

    def __str__(self):
        return self.title

    def get_author_profile(self):
        return self.author.psychologist_profile
