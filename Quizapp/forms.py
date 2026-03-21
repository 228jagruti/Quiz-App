from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser, Quiz, Question

class CustomLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = "Unique ID"

class UnifiedSignUpForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('username', 'first_name')
        labels = {
            'username': 'Unique ID',
            'first_name': 'Full Name',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.help_text = ''
        if 'first_name' in self.fields:
            self.fields['first_name'].required = True

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if username.startswith('stf') and not username.startswith('stf_'):
            pass
        elif username.startswith('stud') and not username.startswith('stud_'):
            pass
        else:
            raise forms.ValidationError("Staff ID must start with 'stf' (e.g. stf10A). Student ID must start with 'stud' (e.g. stud5C001). No underscores allowed.")
        return username

    def save(self, commit=True):
        user = super().save(commit=False)
        if user.username.startswith('stf'):
            user.role = 'ADMIN'
            user.is_staff = True
        elif user.username.startswith('stud'):
            user.role = 'STUDENT'
        
        if commit:
            user.save()
        return user

class QuizForm(forms.ModelForm):
    class Meta:
        model = Quiz
        fields = ['title', 'subject', 'description']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'w-full px-4 py-3 border border-gray-200 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none transition-all text-gray-800 font-semibold'}),
            'subject': forms.Select(attrs={'class': 'w-full px-4 py-3 border border-gray-200 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none transition-all bg-white text-gray-800 font-semibold'}),
            'description': forms.Textarea(attrs={'class': 'w-full px-4 py-3 border border-gray-200 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none transition-all text-gray-800', 'rows': 4}),
        }

class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ['text', 'option_1', 'option_2', 'option_3', 'option_4', 'correct_option']
        labels = {
            'text': 'Question'
        }
