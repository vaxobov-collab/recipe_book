from django.contrib import admin
from django.urls import path, include
from recipes.views import home_view
# Rasm yuklash va ko'rsatish uchun kerakli kutubxonalar:
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home_view, name='home'),
    path('', include('recipes.urls')),
    path('', include('accounts.urls')),
]

# Agar DEBUG=True bo'lsa, media papkasini yuklangan rasmlar uchun ochiq qilamiz
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)