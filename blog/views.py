from django.shortcuts import render,get_object_or_404,redirect
from django.http import HttpResponse,Http404
from . models import *
from . forms import *
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.views.generic import ListView, DetailView
from django.views.decorators.http import require_POST
from django.db.models import Q
from django.contrib.postgres.search import TrigramSimilarity
from itertools import chain
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required


# Create your views here.
def index(request):
    post = None
    if Post.objects.exists():
        post = Post.objects.order_by("?").first()  # یک پست تصادفی
    return render(request, "blog/index.html", {"post": post})

def post_list(request, category=None):
    if category is not None:
        posts = Post.published.filter(category=category)
    else:
        posts = Post.published.all()
    paginator = Paginator(posts, 2)
    page_number = request.GET.get('page', 1)
    try:
        posts = paginator.get_page(page_number)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)
    except PageNotAnInteger:
        posts = paginator.page(1)
    context = {
        'posts': posts,
        'category': category,
    }
    return render(request, "blog/list.html", context)

# class PostListView(ListView):
#     queryset = Post.published.all()
#     context_object_name = 'posts'
#     paginate_by = 2
#     template_name = "blog/list.html"

def post_detail(request, id):
    post = get_object_or_404(Post, id=id, status=Post.Status.PUBLISHED)
    comments = post.comments.filter(active=True)
    form = CommentForm()
    context = {
        'post': post,
        'form': form,
        'comments': comments,
    }

    return render(request, "blog/details.html", context)

# class PostDetailView(DetailView):
#     model = Post
#     template_name = "blog/details.html"

def ticket(request):
    if request.method == "POST":
        form = TicketForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            Ticket.objects.create(message=cd['message'], name=cd['name'],
                                                email=cd['email'], phone=cd['phone'], subject=cd['subject'])
            return redirect('blog:ticket')
    else:
        form = TicketForm()
    return render(request, "forms/ticket.html", {'form': form})

@require_POST
def post_comment(request, post_id):
    post = get_object_or_404(Post, id=post_id, status=Post.Status.PUBLISHED)
    comment = None
    form = CommentForm(data= request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.save()
    context = {
        'post': post,
        'comment': comment,
        'form': form,
    }
    return render(request,"forms/comment.html", context)

def all_comments(request):
    posts = Post.published.filter(author=request.user)

    return render(request, 'blog/all_comments.html', {'posts': posts})

@login_required
def create_post(request):
    post = None
    if request.method == "POST":
        form = CreatePostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            Image.objects.create(image_file=form.cleaned_data['image1'], post=post)
            Image.objects.create(image_file=form.cleaned_data['image2'], post=post)
            return redirect('blog:profile')
    else:
        form = CreatePostForm()

    return render(request, "forms/create-post.html", {'form': form, 'post': post})

def post_search(request):
    query = None
    results = []
    if 'query' in request.GET:
        form = SearchForm(request.GET)
        if form.is_valid():
            query = form.cleaned_data['query']
            post_results_title = Post.published.annotate(
                similarity=TrigramSimilarity('title', query)
            ).filter(similarity__gte=0.1)

            post_results_desc = Post.published.annotate(
                similarity=TrigramSimilarity('description', query)
            ).filter(similarity__gte=0.1)

            image_results_title = Image.objects.annotate(
                similarity=TrigramSimilarity('title', query)
            ).filter(similarity__gt=0.1)

            image_results_desc = Image.objects.annotate(
                similarity=TrigramSimilarity('description', query)
            ).filter(similarity__gt=0.1)

            results = sorted(
                chain(post_results_title, post_results_desc, image_results_title, image_results_desc),
                key=lambda x: -x.similarity
            )

    context = {
        'query': query,
        'results': results,
    }

    return render(request, "blog/search.html", context)

@login_required
def profile(request):
    user = request.user
    posts = Post.published.filter(author=user)

    paginator = Paginator(posts, 2)
    page_number = request.GET.get('page', 1)
    try:
        posts = paginator.get_page(page_number)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)
    except PageNotAnInteger:
        posts = paginator.page(1)

    return render(request, "blog/profile.html", {'posts': posts})

@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if request.method == "POST":
        post.delete()
        return redirect('blog:profile')
    return render(request, 'forms/delete-post.html', {'post': post})

@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if request.method == "POST":
        form = CreatePostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            Image.objects.create(image_file=form.cleaned_data['image1'], post=post)
            Image.objects.create(image_file=form.cleaned_data['image2'], post=post)
            return redirect('blog:profile')
    else:
        form = CreatePostForm(instance=post)

    return render(request, "forms/create-post.html", {'form': form, 'post': post})

@login_required
def delete_image(request, image_id):
    image = get_object_or_404(Image, id=image_id)
    image.delete()
    return redirect('blog:profile')

# def user_login(request):
#     if request.method == "POST":
#         form = LoginForm(request.POST)
#         if form.is_valid():
#             cd = form.cleaned_data
#             user = authenticate(request, username=cd['username'], password=cd['password'])
#             if user is not None:
#                 if user.is_active:
#                     login(request, user)
#                     return redirect('blog:profile')
#                 else:
#                     return HttpResponse("Your account has been disabled")
#             else:
#                 return HttpResponse("You are not logged in")
#     else:
#         form = LoginForm()
#     return render(request, "forms/templates/registration/login.html", {'form': form})

def user_logout(request):
    logout(request)
    return redirect(request.META.get('HTTP_REFERER'))

def register(request):
    if request.method == "POST":
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            Account.objects.create(user=user)
            return render(request, 'registration/register_done.html', {'user': user})
    else:
        form = UserRegisterForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def edit_account(request):
    if request.method == "POST":
        user_form = UserEditForm(request.POST, instance=request.user)
        account_form = AccountEditForm(request.POST, instance=request.user.account, files=request.FILES)
        if user_form.is_valid() and account_form.is_valid():
            user_form.save()
            account_form.save()
    else:
        user_form = UserEditForm(instance=request.user)
        account_form = AccountEditForm(instance=request.user.account)
    context = {
        'user_form': user_form,
        'account_form': account_form,
    }
    return render(request, 'registration/edit_account.html', context)

def user_account(request, author_id):
    author = get_object_or_404(User, id=author_id)
    account = get_object_or_404(Account, user=author)
    context = {
        'author': author,
        'account': account,
    }

    return render(request, 'blog/account.html', context)