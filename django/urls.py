from django.contrib import admin
from django.urls import path
from catalog import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.home, name="home"),
    path("acara/", views.events, name="events"),
    path("acara/<slug:slug>/", views.event_detail, name="event_detail"),
    path("komunitas/", views.chapters, name="chapters"),
    path("arsip/", views.archive, name="archive"),
    path("arsip/<slug:slug>/", views.archive_detail, name="archive_detail"),
    path("kontribusi/", views.contribute, name="contribute"),
    path("kode-etik/", views.conduct, name="conduct"),
    path("<path:old_path>", views.legacy, name="legacy"),
]
