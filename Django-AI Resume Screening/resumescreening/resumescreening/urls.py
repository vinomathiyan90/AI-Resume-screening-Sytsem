from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from core.views import (
    home, about, signup_page, upload_resume,
    candidates_list, candidate_detail,
    admin_dashboard, admin_view_candidate
)

urlpatterns = [

    # Default Django Admin (keep that)
    path('dj-admin/', admin.site.urls),

    # Public Pages
    path('', home, name='home'),
    path('about/', about, name='about'),

    # Authentication
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
    path('signup/', signup_page, name='signup'),

    # User Pages
    path('upload/', upload_resume, name='upload_resume'),
    path('candidates/', candidates_list, name='candidates'),
    path('candidate/<int:id>/', candidate_detail, name='candidate_detail'),

    # Admin Panel (Custom)
    path('admin-dashboard/', admin_dashboard, name='admin_dashboard'),
    path('admin-dashboard/candidate/<int:id>/', admin_view_candidate, name='admin_view_candidate'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
