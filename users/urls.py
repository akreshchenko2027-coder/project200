from django.urls import path
from .views import GitHubCallbackView, GitHubLoginView, RegisterView

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("oauth/github/login/", GitHubLoginView.as_view(), name="github-oauth-login"),
    path("oauth/github/callback/", GitHubCallbackView.as_view(), name="github-oauth-callback"),
]