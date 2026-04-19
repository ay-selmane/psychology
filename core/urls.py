from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect

urlpatterns = [
    path('admin/', admin.site.urls),
    path('i18n/', include('django.conf.urls.i18n')),
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('feed/', include('feed.urls', namespace='feed')),
    path('helpdesk/', include('helpdesk.urls', namespace='helpdesk')),
    path('appointments/', include('appointments.urls', namespace='appointments')),
    # Root redirect to feed (public)
    path('', lambda request: redirect('feed:feed_list'), name='home'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
