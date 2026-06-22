from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages


def dashboard_redirect(request):

    user = request.user

    if user.role == 'student':
        return redirect('student_home')

    elif user.role == 'teacher':
        return redirect('teacher_dashboard')

    elif user.role == 'admin':
        return redirect('/admin/')

def user_login(request):

    if request.method == 'POST':

        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            logout(request)

            login(request, user)

            print("LOGIN SUCCESS:", username)

            if user.role == 'student':
                return redirect('student_home')

            elif user.role == 'teacher':
                return redirect('teacher_dashboard')

            elif user.role == 'admin':
                return redirect('/admin/')

        else:

            print("LOGIN FAILED:", username)

            messages.error(
                request,
                'Invalid username or password'
            )

    return render(request, 'accounts/login.html')


def user_logout(request):

    logout(request)

    return redirect('login')


def logout_view(request):

    logout(request)

    request.session.flush()

    return redirect('login')


def login_view(request):

    if request.user.is_authenticated:

        return redirect('dashboard_redirect')

    return render(request, 'accounts/login.html')