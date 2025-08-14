from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import (
    protected_view,
    AdminOnlyView,
    InvestorRegisterView,
    StartupRegisterView,
    InvestorDashboardView,
    StartupDashboardView,
    home,
    CustomTokenObtainPairView,
    # New views
    InvestorProfileView,
    StartupProfileView,
    InvestorSearchView,
    StartupSearchView,
    ConnectionView,
    ConnectionActionView,
    MessageView,
)

urlpatterns = [
    # Authentication
    path('login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('protected/', protected_view, name='protected'),
    path('admin-only/', AdminOnlyView.as_view(), name='admin_only'),

    # Registration endpoints
    path('register/investor/', InvestorRegisterView.as_view(), name='register_investor'),
    path('register/startup/', StartupRegisterView.as_view(), name='register_startup'),

    # Profile endpoints
    path('profile/investor/', InvestorProfileView.as_view(), name='investor_profile'),
    path('profile/startup/', StartupProfileView.as_view(), name='startup_profile'),

    # Search endpoints
    path('search/investors/', InvestorSearchView.as_view(), name='search_investors'),
    path('search/startups/', StartupSearchView.as_view(), name='search_startups'),

    # Connection endpoints
    path('connections/', ConnectionView.as_view(), name='connections'),
    path('connections/<int:connection_id>/action/', ConnectionActionView.as_view(), name='connection_action'),

    # Message endpoints
    path('connections/<int:connection_id>/messages/', MessageView.as_view(), name='messages'),

    # Dashboard endpoints
    path('investor-dashboard/', InvestorDashboardView.as_view(), name='investor_dashboard'),
    path('startup-dashboard/', StartupDashboardView.as_view(), name='startup_dashboard'),

    # Public homepage
    path('', home, name='home'),
]
