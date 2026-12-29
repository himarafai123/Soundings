from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from studio import views

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("login/", LoginView.as_view(template_name="auth.html"), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("mixes/", views.library, name="library"),
    path("mixes/save/", views.save, name="save"),
    path("mixes/<uuid:pk>/", views.detail, name="detail"),
    path("mixes/<uuid:pk>/update/", views.save, name="update"),
    path("mixes/<uuid:pk>/delete/", views.remove, name="remove"),
]
