from django.urls import path
from . import views

urlpatterns = [

    path('home/', views.home_view, name='student_home'),

    path('fee/', views.fee_view, name='student_fee'),

    path('academics/', views.academics_view, name='student_academics'),

    path('memo/', views.memo_view, name='student_memo'),

    path('chatbot/', views.chatbot_view, name='student_chatbot'),
    
    path('notes/', views.notes_page, name='notes_page'),
    
    path('memo/<int:id>/', views.open_student_memo, name='open_student_memo'),
]