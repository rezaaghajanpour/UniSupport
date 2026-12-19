from django.core.exceptions import ValidationError
from .primitives import password_errors

class UniSupportPasswordValidator:
    def validate(self, password, user=None):
        if password_errors(password):
            raise ValidationError(self.get_help_text(), code='unisupport_password_policy')
    def get_help_text(self):
        return 'رمز باید ۱۵ تا ۱۲۸ نویسه و شامل حرف بزرگ و کوچک انگلیسی و عدد باشد.'
