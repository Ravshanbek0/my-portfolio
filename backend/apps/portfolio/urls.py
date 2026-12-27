from django.urls import path

from . import views

urlpatterns = [
    path("health/", views.HealthView.as_view(), name="health"),
    path("profile/", views.ProfileView.as_view(), name="profile"),
    path("experience/", views.ExperienceListView.as_view(), name="experience-list"),
    path("skills/", views.SkillListView.as_view(), name="skill-list"),
    path("projects/", views.ProjectListView.as_view(), name="project-list"),
    path("projects/<slug:slug>/", views.ProjectDetailView.as_view(), name="project-detail"),
]
