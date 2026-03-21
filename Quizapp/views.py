import re
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import CustomUser, Quiz, Question, Assignment, Attempt, StaffClassAccess
from .forms import UnifiedSignUpForm, QuizForm, QuestionForm, CustomLoginForm
from django.db.models import Count, Avg, Q

def get_staff_students(staff_user):
    allowed_access = StaffClassAccess.objects.filter(staff=staff_user)
    if not allowed_access.exists():
        return CustomUser.objects.none()
    
    query = Q()
    for access in allowed_access:
        prefix = f"stud{access.class_name}{access.division}"
        query |= Q(username__startswith=prefix)
        
    return CustomUser.objects.filter(role='STUDENT').filter(query)

def is_admin(user):
    return user.is_authenticated and user.role == 'ADMIN'

def is_student(user):
    return user.is_authenticated and user.role == 'STUDENT'

def is_principal(user):
    return user.is_authenticated and user.role == 'PRINCIPAL'

def home_view(request):
    if request.user.is_authenticated:
        if request.user.role == 'ADMIN':
            return redirect('admin_dashboard')
        elif request.user.role == 'PRINCIPAL':
            return redirect('principal_dashboard')
        return redirect('student_dashboard')
    return redirect('login')

def login_view(request):
    if request.method == 'POST':
        form = CustomLoginForm(data=request.POST, request=request)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if user.role == 'ADMIN':
                return redirect('admin_dashboard')
            elif user.role == 'PRINCIPAL':
                return redirect('principal_dashboard')
            return redirect('student_dashboard')
    else:
        form = CustomLoginForm()
    return render(request, 'auth/login.html', {'form': form})

def register_view(request):
    if request.method == 'POST':
        form = UnifiedSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Registration successful! Please log in.')
            return redirect('login')
    else:
        form = UnifiedSignUpForm()
    return render(request, 'auth/register.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

from django.db.models import Count, Avg

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    quizzes = Quiz.objects.filter(created_by=request.user)
    
    allowed_students = get_staff_students(request.user)
    total_quizzes = quizzes.count()
    total_students = allowed_students.count()
    total_attempts = Attempt.objects.filter(assignment__quiz__in=quizzes, assignment__student__in=allowed_students).count()

    quizzes_data = []
    for quiz in quizzes:
        attempts = Attempt.objects.filter(assignment__quiz=quiz, assignment__student__in=allowed_students)
        avg_score = attempts.aggregate(Avg('score'))['score__avg'] or 0
        total_q = quiz.questions.count()
        if total_q > 0:
            avg_percentage = round((avg_score / total_q) * 100)
        else:
            avg_percentage = 0
            
        quizzes_data.append({
            'title': quiz.title,
            'avg_percentage': avg_percentage,
            'attempt_count': attempts.count()
        })

    return render(request, 'admin_d/dashboard.html', {
        'quizzes': quizzes,
        'total_quizzes': total_quizzes,
        'total_students': total_students,
        'total_attempts': total_attempts,
        'quizzes_data': quizzes_data,
    })

@login_required
@user_passes_test(is_admin)
def admin_quizzes(request):
    quizzes = Quiz.objects.filter(created_by=request.user)
    return render(request, 'admin_d/quizzes.html', {'quizzes': quizzes})

@login_required
@user_passes_test(is_admin)
def create_quiz(request):
    if request.method == 'POST':
        form = QuizForm(request.POST)
        if form.is_valid():
            quiz = form.save(commit=False)
            quiz.created_by = request.user
            quiz.save()
            messages.success(request, 'Quiz created successfully.')
            return redirect('add_questions', quiz_id=quiz.id)
    else:
        form = QuizForm()
    return render(request, 'admin_d/create_quiz.html', {'form': form})

@login_required
@user_passes_test(is_admin)
def add_questions(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id, created_by=request.user)
    if request.method == 'POST':
        form = QuestionForm(request.POST)
        if form.is_valid():
            question = form.save(commit=False)
            question.quiz = quiz
            question.save()
            messages.success(request, 'Question added successfully.')
            return redirect('add_questions', quiz_id=quiz.id)
    else:
        form = QuestionForm()
    questions = quiz.questions.all()
    return render(request, 'admin_d/add_questions.html', {'form': form, 'quiz': quiz, 'questions': questions})

@login_required
@user_passes_test(is_admin)
def assign_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id, created_by=request.user)
    students = get_staff_students(request.user)
    
    allowed_access = StaffClassAccess.objects.filter(staff=request.user)
    class_options = []
    for access in allowed_access:
        class_options.append({
            'value': f"{access.class_name}_{access.division}",
            'label': f"Class {access.class_name} - Div {access.division}"
        })
        
    if request.method == 'POST':
        selected_class = request.POST.get('class_division')
        if selected_class:
            parts = selected_class.split('_')
            if len(parts) == 2:
                cls_name, div_name = parts
                prefix = f"stud{cls_name}{div_name}"
                target_students = students.filter(username__startswith=prefix)
                count = 0
                for st in target_students:
                    obj, created = Assignment.objects.get_or_create(quiz=quiz, student=st)
                    if created:
                        count += 1
                messages.success(request, f'Successfully assigned quiz to {count} students in Class {cls_name} Div {div_name}.')
        return redirect('assign_quiz', quiz_id=quiz.id)
    
    assignments = Assignment.objects.filter(quiz=quiz, student__in=students).order_by('-assigned_at')

    return render(request, 'admin_d/assign_quiz.html', {
        'quiz': quiz,
        'class_options': class_options,
        'assignments': assignments
    })

@login_required
@user_passes_test(is_admin)
def student_data(request):
    allowed_students = get_staff_students(request.user)
    attempts = Attempt.objects.filter(assignment__student__in=allowed_students).order_by('-completed_at')
    return render(request, 'admin_d/student_data.html', {'attempts': attempts})


@login_required
@user_passes_test(is_admin)
def admin_students(request):
    students = get_staff_students(request.user)
    pattern = re.compile(r'^stud(\d+)([A-Za-z])(\d+)$')
    
    stats = defaultdict(lambda: defaultdict(int))
    for s in students:
        match = pattern.match(s.username)
        if match:
            cls = match.group(1)
            div = match.group(2).upper()
            stats[cls][div] += 1
            
    sorted_stats = {}
    for cls in sorted(stats.keys(), key=lambda x: int(x) if x.isdigit() else x):
        sorted_stats[cls] = {}
        for div in sorted(stats[cls].keys()):
            sorted_stats[cls][div] = stats[cls][div]
            
    return render(request, 'admin_d/students_classes.html', {'stats': sorted_stats})

@login_required
@user_passes_test(is_admin)
def admin_students_class(request, class_name, division):
    students = get_staff_students(request.user)
    pattern = re.compile(r'^stud(\d+)([A-Za-z])(\d+)$')
    
    class_students = []
    for s in students:
        match = pattern.match(s.username)
        if match:
            cls = match.group(1)
            div = match.group(2).upper()
            roll = match.group(3)
            
            if str(cls) == str(class_name) and str(div) == str(division).upper():
                class_students.append({
                    'user': s,
                    'roll': roll
                })
                
    class_students = sorted(class_students, key=lambda x: int(x['roll']) if x['roll'].isdigit() else x['roll'])
    
    return render(request, 'admin_d/students_list.html', {
        'class_name': class_name,
        'division': division,
        'students': class_students
    })

@login_required
@user_passes_test(is_admin)
def admin_create_student(request):
    if request.method == 'POST':
        form = UnifiedSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'Student {user.first_name or user.username} created successfully.')
            return redirect('admin_students')
    else:
        form = UnifiedSignUpForm()
    return render(request, 'admin_d/create_student.html', {'form': form})

@login_required
@user_passes_test(is_student)
def student_dashboard(request):
    attempts = Attempt.objects.filter(assignment__student=request.user).order_by('completed_at')
    return render(request, 'student_d/dashboard.html', {'attempts': attempts})

@login_required
@user_passes_test(is_student)
def student_quizzes(request):
    assignments = Assignment.objects.filter(student=request.user)
    return render(request, 'student_d/my_quizzes.html', {'assignments': assignments})

@login_required
@user_passes_test(is_student)
def take_quiz(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id, student=request.user)
    
    # Check if already attempted
    if Attempt.objects.filter(assignment=assignment).exists():
        messages.info(request, "You have already attempted this quiz.")
        return redirect('student_dashboard')

    quiz = assignment.quiz
    questions = quiz.questions.all()

    if request.method == 'POST':
        score = 0
        for q in questions:
            selected_option = request.POST.get(str(q.id))
            if selected_option == q.correct_option:
                score += 1
        
        attempt = Attempt.objects.create(assignment=assignment, score=score)
        return redirect('quiz_result', attempt_id=attempt.id)

    return render(request, 'student_d/take_quiz.html', {'assignment': assignment, 'quiz': quiz, 'questions': questions})

@login_required
@user_passes_test(is_student)
def quiz_result(request, attempt_id):
    attempt = get_object_or_404(Attempt, id=attempt_id, assignment__student=request.user)
    return render(request, 'student_d/quiz_result.html', {'attempt': attempt})

@login_required
@user_passes_test(is_principal)
def principal_dashboard(request):
    quizzes = Quiz.objects.all()
    total_quizzes = quizzes.count()
    total_students = CustomUser.objects.filter(role='STUDENT').count()
    total_attempts = Attempt.objects.all().count()

    quizzes_data = []
    for quiz in quizzes:
        attempts = Attempt.objects.filter(assignment__quiz=quiz)
        avg_score = attempts.aggregate(Avg('score'))['score__avg'] or 0
        total_q = quiz.questions.count()
        if total_q > 0:
            avg_percentage = round((avg_score / total_q) * 100)
        else:
            avg_percentage = 0
            
        quizzes_data.append({
            'title': quiz.title,
            'avg_percentage': avg_percentage,
            'attempt_count': attempts.count()
        })

    return render(request, 'principal_d/dashboard.html', {
        'total_quizzes': total_quizzes,
        'total_students': total_students,
        'total_attempts': total_attempts,
        'quizzes_data': quizzes_data,
    })

from collections import defaultdict

@login_required
@user_passes_test(is_principal)
def principal_students(request):
    students = CustomUser.objects.filter(role='STUDENT')
    pattern = re.compile(r'^stud(\d+)([A-Za-z])(\d+)$')
    
    stats = defaultdict(lambda: defaultdict(int))
    for s in students:
        match = pattern.match(s.username)
        if match:
            cls = match.group(1)
            div = match.group(2).upper()
            stats[cls][div] += 1
            
    sorted_stats = {}
    for cls in sorted(stats.keys(), key=lambda x: int(x) if x.isdigit() else x):
        sorted_stats[cls] = {}
        for div in sorted(stats[cls].keys()):
            sorted_stats[cls][div] = stats[cls][div]
            
    return render(request, 'principal_d/students_classes.html', {'stats': sorted_stats})

@login_required
@user_passes_test(is_principal)
def principal_students_class(request, class_name, division):
    students = CustomUser.objects.filter(role='STUDENT')
    pattern = re.compile(r'^stud(\d+)([A-Za-z])(\d+)$')
    
    class_students = []
    for s in students:
        match = pattern.match(s.username)
        if match:
            cls = match.group(1)
            div = match.group(2).upper()
            roll = match.group(3)
            
            if str(cls) == str(class_name) and str(div) == str(division).upper():
                class_students.append({
                    'user': s,
                    'roll': roll
                })
                
    class_students = sorted(class_students, key=lambda x: int(x['roll']) if x['roll'].isdigit() else x['roll'])
    
    return render(request, 'principal_d/students_list.html', {
        'class_name': class_name,
        'division': division,
        'students': class_students
    })

@login_required
@user_passes_test(is_principal)
def principal_staff(request):
    staff_members = CustomUser.objects.filter(role='ADMIN').order_by('-date_joined')
    return render(request, 'principal_d/staff_table.html', {'staff_members': staff_members})

@login_required
@user_passes_test(is_principal)
def edit_staff(request, staff_id):
    staff_member = get_object_or_404(CustomUser, id=staff_id, role='ADMIN')
    
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        if first_name is not None:
            staff_member.first_name = first_name
            staff_member.save()
            
        StaffClassAccess.objects.filter(staff=staff_member).delete()
        selected_classes = request.POST.getlist('class_access')
        for sel in selected_classes:
            parts = sel.split('|')
            if len(parts) == 2:
                StaffClassAccess.objects.create(staff=staff_member, class_name=parts[0], division=parts[1])
                
        messages.success(request, f'Staff {staff_member.username} updated.')
        return redirect('principal_staff')
        
    # Discover all classes/divisions from students
    students = CustomUser.objects.filter(role='STUDENT')
    pattern = re.compile(r'^stud(\d+)([A-Za-z])(\d+)$')
    classes = defaultdict(set)
    for s in students:
        match = pattern.match(s.username)
        if match:
            classes[match.group(1)].add(match.group(2).upper())
            
    current_access = StaffClassAccess.objects.filter(staff=staff_member)
    access_set = set(f"{a.class_name}|{a.division}" for a in current_access)
            
    class_list = []
    for cls in sorted(classes.keys(), key=lambda x: int(x) if x.isdigit() else x):
        divs = []
        for div in sorted(list(classes[cls])):
            is_checked = "checked" if f"{cls}|{div}" in access_set else ""
            divs.append({'name': div, 'checked': is_checked})
        class_list.append({'name': cls, 'divisions': divs})
            
    return render(request, 'principal_d/edit_staff.html', {
        'staff': staff_member, 
        'class_list': class_list
    })

@login_required
@user_passes_test(is_principal)
def delete_staff(request, staff_id):
    staff_member = get_object_or_404(CustomUser, id=staff_id, role='ADMIN')
    if request.method == 'POST':
        staff_member.delete()
        messages.success(request, 'Staff member deleted successfully.')
    return redirect('principal_staff')
