from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    
    # Admin URLs
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin_dashboard/quizzes/', views.admin_quizzes, name='admin_quizzes'),
    path('admin_dashboard/create_quiz/', views.create_quiz, name='create_quiz'),
    path('admin_dashboard/add_questions/<int:quiz_id>/', views.add_questions, name='add_questions'),
    path('admin_dashboard/assign_quiz/<int:quiz_id>/', views.assign_quiz, name='assign_quiz'),
    path('admin_dashboard/student_data/', views.student_data, name='student_data'),
    path('admin_dashboard/students/', views.admin_students, name='admin_students'),
    path('admin_dashboard/students/<str:class_name>/<str:division>/', views.admin_students_class, name='admin_students_class'),
    path('admin_dashboard/students/create/', views.admin_create_student, name='admin_create_student'),

    # Student URLs
    path('student_dashboard/', views.student_dashboard, name='student_dashboard'),
    path('student_dashboard/my_quizzes/', views.student_quizzes, name='student_quizzes'),
    path('student_dashboard/take_quiz/<int:assignment_id>/', views.take_quiz, name='take_quiz'),
    path('student_dashboard/quiz_result/<int:attempt_id>/', views.quiz_result, name='quiz_result'),

    # Principal URLs
    path('principal_dashboard/', views.principal_dashboard, name='principal_dashboard'),
    path('principal_dashboard/students/', views.principal_students, name='principal_students'),
    path('principal_dashboard/students/<str:class_name>/<str:division>/', views.principal_students_class, name='principal_students_class'),
    path('principal_dashboard/staff/', views.principal_staff, name='principal_staff'),
    path('principal_dashboard/staff/edit/<int:staff_id>/', views.edit_staff, name='edit_staff'),
    path('principal_dashboard/staff/delete/<int:staff_id>/', views.delete_staff, name='delete_staff'),
]
