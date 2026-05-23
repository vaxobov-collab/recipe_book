from django import forms
from .models import Recipe


class RecipeForm(forms.ModelForm):
    class Meta:
        model = Recipe
        fields = ['title', 'description', 'image']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Inputlarga Bootstrap klasslarini beramiz
        self.fields['title'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Taom nomini kiriting'})
        self.fields['description'].widget.attrs.update(
            {'class': 'form-control', 'rows': 5, 'placeholder': 'Tayyorlanish bosqichlarini yozing...'})
        self.fields['image'].widget.attrs.update({'class': 'form-control'})