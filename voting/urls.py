from django.urls import path
from . import views

app_name = "voting"

urlpatterns = [
    path("", views.poll_list, name="poll_list"),
]
