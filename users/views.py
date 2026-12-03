import secrets
from urllib.parse import urlencode

from django.conf import settings
from django.contrib.auth import get_user_model
from django.shortcuts import redirect
import requests
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import RegisterSerializer

User = get_user_model()


class RegisterView(generics.CreateAPIView):
  queryset = User.objects.all()
  serializer_class = RegisterSerializer
  permission_classes = [permissions.AllowAny]


class GitHubLoginView(APIView):
  permission_classes = [permissions.AllowAny]

  def get(self, request):
    if not settings.GITHUB_CLIENT_ID or not settings.GITHUB_CLIENT_SECRET:
      return Response(
          {"detail": "GitHub OAuth is not configured on the server."},
          status=status.HTTP_503_SERVICE_UNAVAILABLE,
      )

    state = secrets.token_urlsafe(24)
    request.session["github_oauth_state"] = state

    params = {
        "client_id": settings.GITHUB_CLIENT_ID,
        "redirect_uri": settings.GITHUB_REDIRECT_URI,
        "scope": "read:user user:email",
        "state": state,
    }
    authorize_url = f"https://github.com/login/oauth/authorize?{urlencode(params)}"
    return redirect(authorize_url)


class GitHubCallbackView(APIView):
  permission_classes = [permissions.AllowAny]

  def get(self, request):
    oauth_error = request.query_params.get("error")
    if oauth_error:
      return Response(
          {"detail": "GitHub authorization was denied or failed."},
          status=status.HTTP_400_BAD_REQUEST,
      )

    code = request.query_params.get("code")
    state = request.query_params.get("state")
    saved_state = request.session.pop("github_oauth_state", None)

    if not code or not state or not saved_state or state != saved_state:
      return Response(
          {"detail": "Invalid or expired OAuth state parameter."},
          status=status.HTTP_400_BAD_REQUEST,
      )

    try:
      token_response = requests.post(
          "https://github.com/login/oauth/access_token",
          headers={"Accept": "application/json"},
          data={
              "client_id": settings.GITHUB_CLIENT_ID,
              "client_secret": settings.GITHUB_CLIENT_SECRET,
              "code": code,
              "redirect_uri": settings.GITHUB_REDIRECT_URI,
          },
          timeout=10,
      )
      token_response.raise_for_status()
      token_data = token_response.json()
    except requests.RequestException:
      return Response(
          {"detail": "Failed to exchange authorization code with GitHub."},
          status=status.HTTP_502_BAD_GATEWAY,
      )

    provider_access_token = token_data.get("access_token")
    if not provider_access_token:
      return Response(
          {"detail": "GitHub did not return an access token."},
          status=status.HTTP_400_BAD_REQUEST,
      )

    headers = {
        "Authorization": f"Bearer {provider_access_token}",
        "Accept": "application/vnd.github+json",
    }

    try:
      profile_response = requests.get(
          "https://api.github.com/user",
          headers=headers,
          timeout=10,
      )
      profile_response.raise_for_status()
      profile = profile_response.json()
    except requests.RequestException:
      return Response(
          {"detail": "Failed to fetch user profile from GitHub."},
          status=status.HTTP_502_BAD_GATEWAY,
      )

    email = (profile.get("email") or "").strip().lower()
    if not email:
      try:
        emails_response = requests.get(
            "https://api.github.com/user/emails",
            headers=headers,
            timeout=10,
        )
        if emails_response.ok:
          for item in emails_response.json():
            if item.get("primary") and item.get("verified") and item.get("email"):
              email = item["email"].strip().lower()
              break
      except requests.RequestException:
        pass

    gh_login = (profile.get("login") or "").strip()
    base_username = gh_login or f"gh_user_{profile.get('id')}"

    user = None
    if email:
      user = User.objects.filter(email__iexact=email).first()

    if user is None:
      username = base_username
      counter = 1
      while User.objects.filter(username=username).exists():
        username = f"{base_username}_{counter}"
        counter += 1

      user = User.objects.create_user(
          username=username,
          email=email,
      )
      user.set_unusable_password()
      user.role = User.Role.STUDENT
      user.save(update_fields=["password", "role"])

    refresh = RefreshToken.for_user(user)
    return Response(
        {
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": user.role,
            },
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        },
        status=status.HTTP_200_OK,
    )