from django.contrib import admin
from .models import HelpRequest, Message


class MessageInline(admin.TabularInline):
    model  = Message
    extra  = 0
    fields = ['sender', 'body', 'is_read', 'created_at']
    readonly_fields = ['created_at']


@admin.register(HelpRequest)
class HelpRequestAdmin(admin.ModelAdmin):
    list_display  = ['subject', 'student', 'psychologist', 'category', 'status', 'created_at']
    list_filter   = ['status', 'category']
    search_fields = ['subject', 'student__email', 'psychologist__email']
    inlines       = [MessageInline]
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display  = ['request', 'sender', 'is_read', 'created_at']
    list_filter   = ['is_read']
    readonly_fields = ['created_at']
