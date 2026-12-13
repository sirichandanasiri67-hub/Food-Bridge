from django.contrib import admin
from django.urls import path
from core_app import views

urlpatterns = [
    path('admin/', admin.site.split if hasattr(admin.site, 'split') else admin.site.urls),
    
    # Language & Role Select Gateways
    path('', views.language_select_view, name='language_select'),
    path('choose-role/', views.choose_role_view, name='choose_role'),
    
    # Registration pipelines
    path('signup/<str:role>/', views.signup_view, name='signup'),
    path('login/<str:role>/', views.login_view, name='login'),
    
    # Custom dashboards interfaces
    path('dashboard/agent/', views.agent_dashboard, name='agent_dashboard'),
    path('dashboard/receiver/', views.receiver_dashboard, name='receiver_dashboard'),
    path('dashboard/ngo/', views.ngo_dashboard, name='ngo_dashboard'),
    
    # KEYPAD MOBILE IVR REALTIME API ENDPOINT ROUTE
    path('api/ivr/incoming/', views.ivr_call_handler, name='ivr_call_handler'),
]