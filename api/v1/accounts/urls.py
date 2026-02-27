from django.urls import path

from .views import RegisterView, ProfileView, SendVerificationEmailView, VerifyEmailView,LogoutView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView


urlpatterns = [

    path('register/', RegisterView.as_view(), name='register'),
    path('login/', TokenObtainPairView.as_view(), name='login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    path('profile/', ProfileView.as_view(), name='profile'),
    path('send-verification/', SendVerificationEmailView.as_view()),
    path('verify/<uid>/<token>/', VerifyEmailView.as_view()),
    path('logout/', LogoutView.as_view(), name='logout'),
]
