from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('ADMIN', 'Admin'),
        ('STUDENT', 'Student'),
        ('PRINCIPAL', 'Principal'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='STUDENT')

    def is_admin(self):
        return self.role == 'ADMIN'

    def is_student(self):
        return self.role == 'STUDENT'

    def is_principal(self):
        return self.role == 'PRINCIPAL'

class Quiz(models.Model):
    SUBJECT_CHOICES = [
        ('aptitude', 'Aptitude & Logical Reasoning'),
        ('mathematics', 'Mathematics'),
        ('science', 'Science'),
        ('english', 'English & Verbal Ability'),
        ('computer_science', 'Computer Science & IT'),
        ('general_knowledge', 'General Knowledge'),
        ('history', 'History'),
        ('geography', 'Geography'),
        ('economics', 'Economics'),
        ('other', 'Other'),
    ]
    title = models.CharField(max_length=200)
    subject = models.CharField(max_length=50, choices=SUBJECT_CHOICES, default='other')
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role': 'ADMIN'}, related_name='created_quizzes')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Question(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    text = models.CharField(max_length=500)
    option_1 = models.CharField(max_length=200)
    option_2 = models.CharField(max_length=200)
    option_3 = models.CharField(max_length=200)
    option_4 = models.CharField(max_length=200)
    
    CORRECT_OPTION_CHOICES = [
        ('1', 'Option 1'),
        ('2', 'Option 2'),
        ('3', 'Option 3'),
        ('4', 'Option 4'),
    ]
    correct_option = models.CharField(max_length=1, choices=CORRECT_OPTION_CHOICES)

    def __str__(self):
        return self.text

class Assignment(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='assignments')
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role': 'STUDENT'}, related_name='assigned_quizzes')
    assigned_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.quiz.title} assigned to {self.student.username}"

class Attempt(models.Model):
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='attempts')
    score = models.IntegerField(default=0)
    completed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.assignment.student.username} - {self.assignment.quiz.title} - {self.score}"

class StaffClassAccess(models.Model):
    staff = models.ForeignKey(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role': 'ADMIN'}, related_name='class_access')
    class_name = models.CharField(max_length=10)
    division = models.CharField(max_length=10)

    class Meta:
        unique_together = ('staff', 'class_name', 'division')
        
    def __str__(self):
        return f"{self.staff.username} - {self.class_name}{self.division}"
