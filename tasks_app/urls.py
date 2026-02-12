from django.urls import path
from tasks_app import views  # updated import from the renamed app folder

urlpatterns = [
    # ------------------------ DASHBOARD / HOME ------------------------
    path('', views.home, name='home'),

    # ------------------------ AUTHENTICATION ------------------------
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),       # custom login
    path('logout/', views.logout_view, name='logout'),    # custom logout

    # ------------------------ PROJECTS ------------------------
    path('projects/', views.project_list, name='project_list'),
    path('projects/add/', views.project_create, name='project_create'),
    path('projects/edit/<int:pk>/', views.project_edit, name='project_edit'),
    path('projects/delete/<int:pk>/', views.project_delete, name='project_delete'),

    # ------------------------ TASKS INSIDE A PROJECT ------------------------
    path('projects/<int:project_id>/tasks/', views.task_list, name='task_list'),
    path('projects/<int:project_id>/tasks/add/', views.task_create, name='task_create'),
    path('projects/<int:project_id>/tasks/edit/<int:task_id>/', views.task_edit, name='task_edit'),
    path('projects/<int:project_id>/tasks/delete/<int:task_id>/', views.task_delete, name='task_delete'),

    # ------------------------ BOARD VIEW ------------------------
    path('projects/<int:project_id>/board/', views.task_board, name='task_board'),
    path('projects/<int:project_id>/board/update/<int:task_id>/', views.task_update_status, name='task_update_status'),
]
