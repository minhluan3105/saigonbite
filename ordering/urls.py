from django.urls import path

from ordering import views

app_name = "ordering"

urlpatterns = [
    path("", views.home, name="home"),
    path("hub/<int:hub_id>/", views.hub_menu, name="hub-menu"),
    path("health/", views.health, name="health"),
]
