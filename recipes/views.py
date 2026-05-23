
from django.db.models import Q, Count
from django.shortcuts import render, redirect
from django.http import HttpResponseForbidden
from .forms import RecipeForm
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import Recipe, Like,Comment  # Like modelini ham chaqirib olamiz
from django.contrib import messages

def home_view(request):
    # Oxirgi qo'shilgan 3 ta taomni olish
    latest_recipes = Recipe.objects.order_by('-created_at')[:3]

    # Kelgusi darslarda Like tizimini to'liq ulaganimizda
    # eng ko'p like olganlarini ham shu yerda chiqaramiz.

    return render(request, 'recipes/home.html', {
        'latest_recipes': latest_recipes
    })


def recipe_list_view(request):
    recipes = Recipe.objects.all()

    # 1. Qidiruv mantig'i (?search=taom_nomi)
    search_query = request.GET.get('search', '')
    if search_query:
        recipes = recipes.filter(
            Q(title__icontains=search_query) | Q(description__icontains=search_query)
        )

    # 2. Saralash (Filter) mantig'i (?sort=new / ?sort=popular)
    sort_by = request.GET.get('sort', '')
    if sort_by == 'new':
        recipes = recipes.order_by('-created_at')
    elif sort_by == 'popular':
        # Kelajakda Like soniga qarab saralash uchun annotatsiya qilamiz
        recipes = recipes.annotate(like_count=Count('likes')).order_by('-like_count')

    return render(request, 'recipes/recipe_list.html', {
        'recipes': recipes,
        'search_query': search_query,
        'sort_by': sort_by
    })



# ... (Home va List viewlar shu yerda turibdi)

@login_required(login_url='login')
def recipe_create_view(request):
    # Agar foydalanuvchi admin bo'lmasa, kirishni taqiqlaymiz
    if request.user.role != 'admin':
        return HttpResponseForbidden("Sizda taom qo'shish huquqi yo'q! Faqat adminlar qo'sha oladi.")

    if request.method == 'POST':
        # Rasmlar bilan ishlashda request.FILES albatta yozilishi shart
        form = RecipeForm(request.POST, request.FILES)
        if form.is_valid():
            recipe = form.save(commit=False)
            recipe.created_by = request.user  # Taomni qo'shgan adminni bog'laymiz
            recipe.save()
            return redirect('recipe_list')  # TT bo'yicha /recipes/ ga qaytadi
    else:
        form = RecipeForm()

    return render(request, 'recipes/recipe_form.html', {'form': form, 'title': "Yangi taom qo'shish"})


def recipe_detail_view(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)

    # Sharh qoldirish qismi
    if request.method == 'POST' and request.user.is_authenticated:
        comment_text = request.POST.get('comment_text')
        if comment_text:
            Comment.objects.create(
                recipe=recipe,
                user=request.user,
                text=comment_text
            )
            return redirect('recipe_detail', pk=pk)

    comments = recipe.comments.all().order_by('-created_at')

    # Taomga tegishli jami layklar soni va foydalanuvchi bosgan-bosmagani
    total_likes = Like.objects.filter(recipe=recipe).count()
    user_liked = False
    if request.user.is_authenticated:
        user_liked = Like.objects.filter(recipe=recipe, user=request.user).exists()

    return render(request, 'recipes/recipe_detail.html', {
        'recipe': recipe,
        'comments': comments,
        'total_likes': total_likes,
        'user_liked': user_liked
    })


@login_required(login_url='login')
def recipe_like_ajax(request, pk):
    if request.method == "POST":
        recipe = get_object_or_404(Recipe, pk=pk)
        user = request.user

        # Siz ochgan Like modeli orqali bazadan qidiramiz
        like_queryset = Like.objects.filter(recipe=recipe, user=user)

        if like_queryset.exists():
            like_queryset.delete()  # Agar layk bo'lsa, o'chiramiz
            liked = False
        else:
            Like.objects.create(recipe=recipe, user=user)  # Bo'lmasa, yangi layk ochamiz
            liked = True

        # Taomga bosilgan jami layklar sonini hisoblaymiz
        total_likes = Like.objects.filter(recipe=recipe).count()

        return JsonResponse({
            'liked': liked,
            'like_count': total_likes
        })

    return JsonResponse({'error': 'Noto\'g\'ri so\'rov'}, status=400)



@login_required(login_url='login')
def recipe_comment_ajax(request, pk):
    if request.method == "POST":
        import json
        data = json.loads(request.body)
        comment_text = data.get('comment_text')

        if comment_text:
            recipe = get_object_or_404(Recipe, pk=pk)
            comment = Comment.objects.create(
                recipe=recipe,
                user=request.user,
                text=comment_text
            )

            # Yangi qo'shilgan sharh ma'lumotlarini qaytaramiz
            return JsonResponse({
                'success': True,
                'username': comment.user.username,
                'text': comment.text,
                'created_at': comment.created_at.strftime("%d-%b, %Y, %H:%M"),
                'total_comments': recipe.comments.count()
            })

    return JsonResponse({'success': False, 'error': 'Xato so\'rov'}, status=400)



# 1. Taomni tahrirlash
@login_required(login_url='login')
def recipe_edit_view(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    # Faqat admin yoki taomni qo'shgan odam tahrirlay oladi
    if request.user.role != 'admin' and recipe.created_by != request.user:
        return HttpResponseForbidden("Sizda tahrirlash huquqi yo'q!")

    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES, instance=recipe)
        if form.is_valid():
            form.save()
            messages.success(request, "Taom muvaffaqiyatli tahrirlandi!")
            return redirect('recipe_detail', pk=pk)
    else:
        form = RecipeForm(instance=recipe)
    return render(request, 'recipes/recipe_form.html', {'form': form, 'title': "Taomni tahrirlash"})


# 2. Taomni o'chirish
@login_required(login_url='login')
def recipe_delete_view(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if request.user.role != 'admin' and recipe.created_by != request.user:
        return HttpResponseForbidden("Sizda o'chirish huquqi yo'q!")

    if request.method == 'POST':
        recipe.delete()
        messages.warning(request, "Taom o'chirib tashlandi.")
        return redirect('recipe_list')
    return render(request, 'recipes/recipe_confirm_delete.html', {'recipe': recipe})


# 3. Profil sahifasi
@login_required(login_url='login')
def profile_view(request):
    # Foydalanuvchi yoqtirgan taomlari
    liked_recipes = Recipe.objects.filter(like__user=request.user)
    # Foydalanuvchi o'zi qo'shgan taomlari
    my_recipes = Recipe.objects.filter(created_by=request.user)

    return render(request, 'accounts/profile.html', {
        'liked_recipes': liked_recipes,
        'my_recipes': my_recipes
    })