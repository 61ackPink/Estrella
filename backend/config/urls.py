"""
Estrella 根路由配置
"""

from django.urls import include, path


urlpatterns = [
    path("api/users/", include("estrella.apps.users.api.urls")),
]