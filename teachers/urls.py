from django.urls import path

from . import views

urlpatterns = [

    path(
        'dashboard/',
        views.teacher_dashboard,
        name='teacher_dashboard'
    ),

    path(
        'home/',
        views.teacher_home,
        name='teacher_home'
    ),

    path(
        'students/',
        views.students_page,
        name='teacher_students'
    ),


    path(
        'add-marks/',
        views.add_marks,
        name='add_marks'
    ),

    path(
        'add-attendance/',
        views.add_attendance,
        name='add_attendance'
    ),

    path(
        'upload-notes/',
        views.upload_notes,
        name='upload_notes'
    ),
    
    path(
        'edit-marks/<int:id>/',
        views.edit_marks,
        name='edit_marks'
    ),
    
    path(
        'edit-attendance/<int:id>/',
        views.edit_attendance,
        name='edit_attendance'
    ),
    
    path(
        'notes/',
        views.teacher_notes,
        name='teacher_notes'
    ),

    path(
        'delete-note/<int:id>/',
        views.delete_note,
        name='delete_note'
    ),
    
    path(
        'memos/',
        views.teacher_memos,
        name='teacher_memos'
    ),

    path(
        'memo/<int:id>/',
        views.open_teacher_memo,
        name='open_teacher_memo'
    ),
    
    path(
        'chatbot/',
        views.teacher_chatbot,
        name='teacher_chatbot'
    ),
    
    path('student/<int:student_id>/', views.student_detail, name='student_detail')
]