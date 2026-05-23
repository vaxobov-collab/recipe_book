from django.shortcuts import  redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from .forms import SignUpForm
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from recipes.models import Recipe, Like  # Retsept modellarini chaqiramiz

def register_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():  # Formani tekshiramiz
            user = form.save()
            login(request, user)  # Ro'yxatdan o'tishi bilan srazu tizimga kirgizamiz
            return redirect('home')  # Keyinchalik bosh sahifaga yo'naltiramiz
    else:
        form = SignUpForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
        # Login formasidagi inputlarga ham Bootstrap klassini qo'shamiz
        for field_name, field in form.fields.items():
            field.widget.attrs.update({'class': 'form-control'})

    return render(request, 'accounts/login.html', {'form': form})

def logout_view(request):
    logout(request)
    # Tizimdan chiqqach, taomlar ro'yxati turgan bosh sahifaga otkazadi
    return redirect('recipe_list')




@login_required(login_url='login')
def profile_view(request):
    # Foydalanuvchi o'zi qo'shgan taomlar
    my_recipes = Recipe.objects.filter(created_by=request.user)

    # Foydalanuvchi layk bosgan taomlar
    liked_recipes = Recipe.objects.filter(likes__user=request.user)

    return render(request, 'accounts/profile.html', {
        'my_recipes': my_recipes,
        'liked_recipes': liked_recipes
    })