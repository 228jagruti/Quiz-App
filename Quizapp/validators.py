from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model

class UniquePasswordValidator:
    def validate(self, password, user=None):
        User = get_user_model()
        # Iterate over all users and check if they have this exact password
        for existing_user in User.objects.all():
            if existing_user.check_password(password):
                raise ValidationError("password already exists use different password")

    def get_help_text(self):
        return ""
