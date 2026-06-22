from memo.models import Memo, MemoRead
from django.utils import timezone
from django.db import models
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Teacher
from students.models import Student
from academics.models import Marks, Attendance, Timetable
from notes.models import Notes
from django.views.decorators.cache import never_cache
from collections import defaultdict
from fees.models import Fee
from django.db.models import Avg
from management.models import Subject
from django.db.models import F, ExpressionWrapper, FloatField

@never_cache
@login_required
def teacher_dashboard(request):

    if request.user.role != 'teacher':
        return redirect('login')

    teacher = Teacher.objects.filter(
        user=request.user
    ).first()

    if not teacher:
        return redirect('login')
    
    memos = Memo.objects.filter(

        created_at__gte=request.user.created_at,

    ).filter(

        models.Q(target_role='teacher') |

        models.Q(target_role='both')

    ).filter(

        models.Q(memo_type='ALL') |

        models.Q(
            memo_type='DEPARTMENT',
            department=teacher.department
        ) |

        models.Q(
            memo_type='INDIVIDUAL',
            individual_user=request.user
        )

    ).order_by('-created_at')
    
    unread_count = 0

    for memo in memos:

        read_obj, created = MemoRead.objects.get_or_create(
            memo=memo,
            user=request.user
        )

        if not read_obj.is_read:

            unread_count += 1

            

    #  FILTERED DATA
    students = Student.objects.filter(course=teacher.department)
    marks = Marks.objects.filter(student__course=teacher.department)
    attendance = Attendance.objects.filter(student__course=teacher.department)

    timetable = Timetable.objects.filter(department=teacher.department)
    notes = Notes.objects.filter(teacher=teacher)

    context = {
        'teacher': teacher,
        'students': students,
        'marks': marks,
        'attendance': attendance,
        'timetable': timetable,
        'notes': notes,
        'memos': memos,
        'unread_count': unread_count,
    }

    return render(request, 'teachers/home.html', context)

def add_marks(request):
    teacher = Teacher.objects.filter(
        user=request.user
    ).first()

    if not teacher:
        return redirect('login')

    if request.method == 'POST':
        student_id = request.POST['student']
        subject = request.POST['subject']
        ia1 = request.POST['ia1']
        ia2 = request.POST['ia2']

        student = Student.objects.get(id=student_id)

        # 🔒 SECURITY CHECK
        if student.course != teacher.department:
            return redirect('teacher_dashboard')

        Marks.objects.create(
            student=student,
            subject=subject,
            ia1=ia1,
            ia2=ia2,
            updated_by=teacher.user.full_name
        )

        return redirect('teacher_dashboard')

    students = Student.objects.filter(course=teacher.department)

    return render(request, 'teachers/add_marks.html', {'students': students})

@login_required
def add_attendance(request):

    teacher = Teacher.objects.filter(
        user=request.user
    ).first()

    if not teacher:
        return redirect('login')

    students = Student.objects.filter(
        course=teacher.department
    )

    if request.method == 'POST':

        student_id = request.POST['student']

        subject = request.POST['subject']

        total_classes = int(request.POST['total_classes'])

        attended_classes = int(request.POST['attended_classes'])

        student = Student.objects.get(id=student_id)

        Attendance.objects.create(
            student=student,
            subject=subject,
            total_classes=total_classes,
            attended_classes=attended_classes,
            updated_by=teacher.user.full_name,
        )

        return redirect('teacher_dashboard')

    return render(
        request,
        'teachers/add_attendance.html',
        {'students': students}
    )
    
@never_cache
@login_required
def upload_notes(request):

    teacher = Teacher.objects.filter(
        user=request.user
    ).first()

    if not teacher:
        return redirect('login')

    if request.method == 'POST':

        subject = request.POST.get('subject')
        file = request.FILES.get('file')

        Notes.objects.create(
            teacher=teacher,
            subject=subject,
            file=file
        )

        return redirect('teacher_notes')

    return redirect('teacher_notes')

@never_cache
@login_required
def teacher_home(request):

    teacher = Teacher.objects.filter(
        user=request.user
    ).first()

    if not teacher:
        return redirect('login')

    context = {

        'teacher': teacher
    }

    return render(
        request,
        'teachers/home.html',
        context
    )
    
@never_cache
@login_required
def students_page(request):

    teacher = Teacher.objects.filter(
        user=request.user
    ).first()

    if not teacher:
        return redirect('login')

    students = Student.objects.filter(
        course=teacher.department
    ).order_by('semester')

    semester_students = defaultdict(list)

    for s in students:

        semester_students[s.semester].append(s)

    context = {

        'teacher': teacher,

        'semester_students': dict(semester_students)
    }

    return render(
        request,
        'teachers/students.html',
        context
    )

@login_required
def student_detail(request, student_id):

    teacher = Teacher.objects.filter(
        user=request.user
    ).first()

    if not teacher:
        return redirect('login')

    student = Student.objects.get(
        id=student_id
    )

    if student.course != teacher.department:

        return redirect('teacher_students')

    if request.method == 'POST':

        subject_name = request.POST.get('save_subject')

        if not subject_name:
            return redirect('student_detail', student_id=student.id)

        ia1 = int(request.POST.get(f'ia1_{subject_name}') or 0)
        ia2 = int(request.POST.get(f'ia2_{subject_name}') or 0)
        total_classes = int(request.POST.get(f'total_{subject_name}') or 0)
        attended_classes = int(request.POST.get(f'attended_{subject_name}') or 0)

        Marks.objects.update_or_create(

            student=student,

            subject=subject_name.strip(),

            defaults={

                'ia1': ia1,

                'ia2': ia2,
                
                
                'updated_by':
                teacher.user.full_name
            }
        )

        attendance_obj, created = Attendance.objects.update_or_create(
            student=student,
            subject=subject_name.strip(),
            defaults={
                'total_classes': total_classes,
                'attended_classes': attended_classes,
                'updated_by': teacher.user.full_name
            }
        )

        attendance_obj.save()   # 🔥 IMPORTANT: forces recalculation

        return redirect('student_detail', student_id=student.id)

    subjects = Subject.objects.filter(

        course=student.course,

        semester=student.semester,

        is_active=True

    )

    student_data = []

    for subject in subjects:

        mark = Marks.objects.filter(
            student=student,
            subject=subject.subject_name
        ).first()

        attendance = Attendance.objects.filter(
            student=student,
            subject=subject.subject_name
        ).first()

        student_data.append({
            'subject_code': subject.subject_code,
            'subject': subject.subject_name,
            'mark': mark,
            'attendance': attendance,

            
            'avg': ((int(mark.ia1 or 0) + int(mark.ia2 or 0)) / 2) if mark else None,
        })

    context = {

        'student': student,

        'student_data': student_data,
    }

    return render(

        request,

        'teachers/student_detail.html',

        context
    )
    
@login_required
def edit_marks(request, id):

    teacher = Teacher.objects.filter(
        user=request.user
    ).first()

    if not teacher:
        return redirect('login')

    mark = Marks.objects.get(id=id)

    if mark.student.course != teacher.department:

        return redirect('teacher_home')

    if request.method == 'POST':

        mark.ia1 = request.POST['ia1']

        mark.ia2 = request.POST['ia2']
        mark.updated_by = teacher.user.full_name
        mark.save()

        return redirect(
            'student_detail',
            id=mark.student.id
        )

    context = {

        'mark': mark
    }

    return render(
        request,
        'teachers/edit_marks.html',
        context
    )

@login_required
def edit_attendance(request, id):

    teacher = Teacher.objects.filter(
        user=request.user
    ).first()

    if not teacher:
        return redirect('login')

    attendance = Attendance.objects.get(id=id)

    # SECURITY CHECK

    if attendance.student.course != teacher.department:

        return redirect('teacher_home')

    if request.method == 'POST':

        attendance.total_classes = int(request.POST['total_classes'])
        attendance.attended_classes = int(request.POST['attended_classes'])
        attendance.updated_by = teacher.user.full_name

        if attendance.total_classes > 0:
            attendance.percentage = round(
                (attendance.attended_classes / attendance.total_classes) * 100
            )
        else:
            attendance.percentage = 0

        attendance.save()

        return redirect(
            'student_detail',
            id=attendance.student.id
        )

    context = {

        'attendance': attendance
    }

    return render(
        request,
        'teachers/edit_attendance.html',
        context
    )

    
    
@login_required
def teacher_notes(request):

    teacher = Teacher.objects.filter(
        user=request.user
    ).first()

    if not teacher:
        return redirect('login')

    notes = Notes.objects.filter(
        teacher=teacher
    )

    context = {

        'teacher': teacher,

        'notes': notes,
    }

    return render(
        request,
        'teachers/notes.html',
        context
    )


@login_required
def delete_note(request, id):

    teacher = Teacher.objects.filter(
        user=request.user
    ).first()

    if not teacher:
        return redirect('login')

    note = Notes.objects.get(id=id)

    # SECURITY CHECK

    if note.teacher != teacher:

        return redirect('teacher_notes')

    note.delete()

    return redirect('teacher_notes')

@never_cache
@login_required
def teacher_memos(request):

    teacher = Teacher.objects.filter(
        user=request.user
    ).first()

    if not teacher:
        return redirect('login')

    memos = Memo.objects.filter(
        
        created_at__gte=request.user.created_at,

    ).filter(

        models.Q(target_role='teacher') |

        models.Q(target_role='both')

    ).filter(

        models.Q(memo_type='ALL') |

        models.Q(
            memo_type='DEPARTMENT',
            department=teacher.department
        ) |

        models.Q(
            memo_type='INDIVIDUAL',
            individual_user=request.user
        )

    ).order_by('-created_at')

    memo_reads = {}

    unread_count = 0

    for memo in memos:

        read_obj, created = MemoRead.objects.get_or_create(
            memo=memo,
            user=request.user
        )

        memo_reads[memo.id] = read_obj

        if not read_obj.is_read:

            unread_count += 1

    context = {

        'teacher': teacher,

        'memos': memos,

        'memo_reads': memo_reads,

        'unread_count': unread_count,
    }

    return render(
        request,
        'teachers/memos.html',
        context
    )

@never_cache
@login_required
def open_teacher_memo(request, id):

    teacher = Teacher.objects.filter(
        user=request.user
    ).first()

    if not teacher:
        return redirect('login')

    memo = Memo.objects.get(id=id)

    read_obj, created = MemoRead.objects.get_or_create(
        memo=memo,
        user=request.user
    )

    # MARK AS READ

    if not read_obj.is_read:

        read_obj.is_read = True

        read_obj.read_at = timezone.now()

        read_obj.save()

    context = {

        'teacher': teacher,

        'memo': memo,
    }

    return render(
        request,
        'teachers/open_memo.html',
        context
    )
    
@login_required
def teacher_chatbot(request):

    teacher = Teacher.objects.filter(
        user=request.user
    ).first()

    if not teacher:
        return redirect('login')

    response = ""

    query = ""

    if request.method == 'POST':

        query = request.POST.get('query').lower()

        # GREETINGS

        if query in ['hi', 'hello', 'hey']:

            response = f"""
            Hello {teacher.user.full_name} 👋
            How can I help you today?
            """

        # TOTAL STUDENTS

        elif 'total students' in query:

            total = Student.objects.filter(
                course=teacher.department
            ).count()

            response = f"""
            Total students in
            {teacher.department}:
            {total}
            """

        # TOPPER

        elif 'topper' in query:

            topper = Marks.objects.filter(
                student__course=teacher.department
            ).annotate(
                avg_marks=ExpressionWrapper(
                    (F('ia1') + F('ia2')) / 2.0,
                    output_field=FloatField()
                )
            ).values(
                'student__user__full_name'
            ).order_by('-avg_marks').first()

            if topper:

                response = f"""
                Department topper is
                {topper['student__user__full_name']}
                with average
                {round(topper['avg_marks'], 2)}
                """

            else:

                response = "No marks data found."

        # ATTENDANCE SHORTAGE

        elif 'attendance shortage' in query:

            shortage = Attendance.objects.annotate(
                percentage=ExpressionWrapper(
                    (F('attended_classes') * 100.0) / F('total_classes'),
                    output_field=FloatField()
                )
            ).filter(
                student__course=teacher.department,
                percentage__lt=75
            )

            if shortage:

                response = "<b>Students below 75% attendance:</b><br><br>"

                for s in shortage:

                    response += f"""
                    {s.student.user.full_name}
                    -
                    {s.subject}
                    -
                    {s.percentage}%<br>
                    """

            else:

                response = """
                No attendance shortage found.
                """

        # MEMO

        elif 'memo' in query:

            total = Memo.objects.filter(
                target_role='teacher'
            ).count()

            response = f"""
            You currently have
            {total} memos.
            """

        # NOTES

        elif 'notes' in query:

            total = Notes.objects.filter(
                teacher=teacher
            ).count()

            response = f"""
            You uploaded
            {total} notes.
            """

        # HELP

        elif 'help' in query:

            response = """
            You can ask:

            • Total students
            • Topper
            • Attendance shortage
            • Notes
            • Memo
            """

        else:

            response = """
            Sorry,
            I couldn't understand that.
            """

    context = {

        'teacher': teacher,

        'query': query,

        'response': response,
    }

    return render(
        request,
        'teachers/chatbot.html',
        context
    )