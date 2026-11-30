from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path(
        "delete-chat/<int:chat_id>/",
        views.delete_chat,
        name="delete_chat",
    ),
]
