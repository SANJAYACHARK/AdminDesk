from django.db import models
from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from django.utils import timezone
from .models import Student, ChatHistory
from academics.models import Marks, Attendance, Timetable
from fees.models import Fee
from notes.models import Notes
from memo.models import Memo, MemoRead
from management.models import Subject

# COMMON FUNCTION

def get_student_data(request):

    student = Student.objects.filter(
        user=request.user
    ).first()

    if not student:

        return {

            'student': None,
            'marks': [],
            'attendance': [],
            'fee': None,
            'timetable': [],
            'notes': [],
            'memos': [],
            'unread_count': 0,
        }
    memos = Memo.objects.filter(
        models.Q(target_role='student') |
        models.Q(target_role='both'),

        created_at__gte=request.user.date_joined

    ).filter(
        models.Q(memo_type='ALL') |
        models.Q(
            memo_type='DEPARTMENT',
            department=student.course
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

    marks = Marks.objects.filter(student=student)
    attendance = Attendance.objects.filter(student=student)
    fee = Fee.objects.filter(student=student).first()
    timetable = Timetable.objects.filter(
        department=student.course
    )

    notes = Notes.objects.all()
    context = {
        'student': student,
        'marks': marks,
        'attendance': attendance,
        'fee': fee,
        'timetable': timetable,
        'notes': notes,
        'memos': memos,
        'unread_count': unread_count,
    }

    return context


# HOME PAGE

@never_cache
@login_required
def home_view(request):

    context = get_student_data(request)

    return render(
        request,
        'students/home.html',
        context
    )

# FEE PAGE

@never_cache
@login_required
def fee_view(request):

    context = get_student_data(request)

    return render(
        request,
        'students/fee.html',
        context
    )


# ACADEMICS PAGE


@never_cache
@login_required
def academics_view(request):

    student = Student.objects.filter(
        user=request.user
    ).first()

    if not student:
        return redirect('login')
    subjects = Subject.objects.filter(
        course=student.course,
        semester=student.semester,
        is_active=True
    )

    academic_data = []
    for subject in subjects:
        
        mark = Marks.objects.filter(
            student=student,
            subject=subject.subject_name
        ).first()

        attendance = Attendance.objects.filter(
            student=student,
            subject=subject.subject_name
        ).first()

        academic_data.append({
            'subject_code': subject.subject_code,

            'subject': subject.subject_name,
            'ia1': mark.ia1 or 0 if mark else None,
            'ia2': mark.ia2 or 0 if mark else None,
            'avg': (((mark.ia1 or 0) + (mark.ia2 or 0)) / 2) if mark else None,
            'updated_by_marks': mark.updated_by if mark else None,

            'total_classes':
            attendance.total_classes
            if attendance else None,

            'attended_classes':
            attendance.attended_classes
            if attendance else None,

            'percentage': (
                round((attendance.attended_classes / attendance.total_classes) * 100)
                if attendance and attendance and attendance.total_classes > 0
                else None
            ),
            'updated_by_attendance':
            attendance.updated_by
            if attendance else None,
        })

    context = {

        'student': student,

        'academic_data': academic_data,
    }

    return render(

        request,

        'students/academics.html',

        context
    )


# ==========================================
# MEMO PAGE
# ==========================================

@never_cache
@login_required
def memo_view(request):

    student = Student.objects.filter(
        user=request.user
    ).first()
    if not student:
        return redirect('login')
    
    memos = Memo.objects.filter(
        models.Q(target_role='student') |
        models.Q(target_role='both'),

        created_at__gte=request.user.date_joined

    ).filter(

        models.Q(memo_type='ALL') |

        models.Q(
            memo_type='DEPARTMENT',
            department=student.course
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

        'student': student,

        'memos': memos,

        'memo_reads': memo_reads,

        'unread_count': unread_count,
    }

    return render(
        request,
        'students/memos.html',
        context
    )

@never_cache
@login_required
def open_student_memo(request, id):

    student = Student.objects.filter(
        user=request.user
    ).first()
    if not student:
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

        'student': student,

        'memo': memo,
    }

    return render(
        request,
        'students/open_memo.html',
        context
    )
# ==========================================
# CHATBOT PAGE
# ==========================================

@never_cache
@login_required
def chatbot_view(request):

    context = get_student_data(request)

    chat_history = ChatHistory.objects.filter(
        user=request.user
    ).order_by('created_at')

    response = ""
    query = ""

    if request.method == 'POST':
        query = request.POST.get('query').lower().strip()

        student = context['student']

        marks = context['marks']
        attendance = context['attendance']
        fee = context['fee']

        # =====================================
        # GREETINGS
        # =====================================

        greetings = [
            'hi',
            'hello',
            'hey',
            'good morning',
            'good evening',
            'good afternoon'
        ]

        if query in greetings:

            response = f"""
            Hello {request.user.full_name} 👋<br><br>

            I am AdminDesk AI Assistant 🤖<br><br>

            I can help you with:
            <br><br>

            • IA Marks<br>
            • Attendance<br>
            • Fees<br>
            • Timetable<br>
            • Notes<br>
            • Memos
            """

        # =====================================
        # HOW ARE YOU
        # =====================================

        elif 'how are you' in query:

            response = """
            I am doing great 😊<br><br>
            How can I help you today?
            """

        # =====================================
        # NAME
        # =====================================

        elif 'your name' in query:

            response = """
            I am AdminDesk AI Assistant 🤖
            """

        # =====================================
        # HELP
        # =====================================

        elif 'help' in query or 'what can you do' in query:

            response = """
            I can help you with:
            <br><br>

            • IA Marks<br>
            • Attendance<br>
            • Fees<br>
            • Timetable<br>
            • Notes<br>
            • Memos
            """

        # =====================================
        # MARKS
        # =====================================

        elif (
            'mark' in query or
            'marks' in query or
            'ia' in query or
            'score' in query
        ):

            if marks.exists():

                response = "<h5>Your IA Marks</h5><br>"

                for m in marks:

                    avg = (m.ia1 + m.ia2) / 2

                    response += f"""
                    <div style='margin-bottom:15px;'>

                    <b>{m.subject}</b><br>

                    IA1 : {m.ia1}<br>

                    IA2 : {m.ia2}<br>

                    Average : {avg}

                    </div>
                    """

            else:

                response = "No marks available."

        # =====================================
        # ATTENDANCE
        # =====================================

        elif (
            'attendance' in query or
            'present' in query or
            'percentage' in query
        ):

            if attendance.exists():

                response = "<h5>Your Attendance</h5><br>"

                for a in attendance:

                    response += f"""
                    <div style='margin-bottom:15px;'>

                    <b>{a.subject}</b><br>

                    Total Classes : {a.total_classes}<br>

                    Attended : {a.attended_classes}<br>

                    Percentage : {a.percentage}%

                    </div>
                    """

            else:

                response = "No attendance data available."

        # =====================================
        # FEES
        # =====================================

        elif (
            'fee' in query or
            'fees' in query or
            'payment' in query or
            'balance' in query
        ):

            if fee:

                response = f"""
                <h5>Fee Details</h5>

                <br>

                Total Fee : ₹{fee.total_fee}<br>

                Paid Amount : ₹{fee.paid}<br>

                Balance : ₹{fee.balance}
                """

            else:

                response = "No fee data available."

        # =====================================
        # TIMETABLE
        # =====================================

        elif (
            'timetable' in query or
            'class timing' in query or
            'schedule' in query
        ):

            timetable = context['timetable']

            if timetable.exists():

                response = "<h5>Your Timetable</h5><br>"

                for t in timetable:

                    response += f"""
                    <b>{t.day}</b><br>

                    {t.subject} :
                    {t.time}<br><br>
                    """

            else:

                response = "No timetable found."

        # =====================================
        # NOTES
        # =====================================

        elif (
            'notes' in query or
            'pdf' in query or
            'study material' in query
        ):

            notes = context['notes']

            if notes.exists():

                response = "<h5>Available Notes</h5><br>"

                for n in notes:

                    response += f"""
                    • {n.subject}<br>
                    """

            else:

                response = "No notes available."

        # =====================================
        # MEMOS
        # =====================================

        elif (
            'memo' in query or
            'notification' in query or
            'announcement' in query
        ):

            memos = context['memos']

            if memos.exists():

                latest = memos.first()

                response = f"""
                <h5>Latest Memo</h5>

                <br>

                <b>{latest.title}</b><br><br>

                {latest.message}
                """

            else:

                response = "No memos available."

        # =====================================
        # FALLBACK RESPONSE
        # =====================================

        else:

            response = f"""
            Sorry {request.user.full_name},
            I couldn't understand that question 😅
            <br><br>

            Try asking things like:
            <br><br>

            • Show my IA marks<br>
            • What is my attendance?<br>
            • Fee balance<br>
            • Show timetable<br>
            • Any new memo?<br>
            • Show notes
            """
    if query and response:

        ChatHistory.objects.create(
            user=request.user,
            question=query,
            answer=response
        )
    
    context['response'] = response
    context['query'] = query
    context['chat_history'] = chat_history
    
    chat_history = ChatHistory.objects.filter(
        user=request.user
    ).order_by('created_at')
        
    return render(
        request,
        'students/chatbot.html',
        context
    )
    
@never_cache
@login_required
def notes_page(request):

    student = Student.objects.filter(
        user=request.user
    ).first()
    if not student:
        return redirect('login')
    
    notes = Notes.objects.filter(
        teacher__department=student.course
    )

    context = {

        'student': student,

        'notes': notes,
    }

    return render(
        request,
        'students/notes.html',
        context
    )