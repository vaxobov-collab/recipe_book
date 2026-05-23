from django.contrib.auth.forms import UserCreationForm
from .models import User

class SignUpForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'role')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Formadagi har bir maydonga Bootstrapning 'form-control' klassini qo'shamiz
        for field_name, field in self.fields.items():
            field.widget.attrs.update({'class': 'form-control'})