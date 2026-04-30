from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('unit3_forms.urls')),
    path('graphs/', include('graphs.urls')),
]
