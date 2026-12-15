"""Публикации, профили пользователей и комментарии."""

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.timezone import now
from django.views.decorators.http import require_POST

from core.constants import POSTS_BY_PAGE
from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Comment, Post, User


def published():
    """Определить условия видимости поста на момент запроса."""
    return Q(is_published=True, pub_date__lte=now(),
             category__is_published=True)


def post_page(request, posts):
    """Получить страницу публикаций с авторами и числом комментариев."""
    posts = posts.select_related('author', 'category', 'location').annotate(
        comment_count=Count('comments')
    ).order_by('-pub_date', '-pk')
    return Paginator(posts, POSTS_BY_PAGE).get_page(request.GET.get('page'))


def index(request):
    """Показать ленту опубликованных записей."""
    posts = Post.objects.filter(published())
    return render(request, 'blog/index.html', {
        'page_obj': post_page(request, posts),
    })


def category_posts(request, category_slug):
    """Показать доступные записи выбранной категории."""
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True
    )
    posts = category.posts.filter(published())
    return render(request, 'blog/category.html', {
        'category': category,
        'page_obj': post_page(request, posts),
    })


def profile(request, username):
    """Показать владельцу все его записи, остальным только опубликованные."""
    author = get_object_or_404(User, username=username)
    posts = author.posts.all()
    if author != request.user:
        posts = posts.filter(published())
    return render(request, 'blog/profile.html', {
        'profile': author,
        'page_obj': post_page(request, posts),
    })


@login_required
def edit_profile(request):
    """Изменить данные текущего пользователя."""
    form = ProfileForm(
        request.POST if request.method == 'POST' else None,
        instance=request.user,
    )
    if form.is_valid():
        user = form.save()
        return redirect('blog:profile', username=user.username)
    return render(request, 'blog/user.html', {'form': form})


def visible_post(request, post_id):
    """Разрешить автору прямой доступ к своим скрытым и будущим записям."""
    conditions = published()
    if request.user.is_authenticated:
        conditions |= Q(author=request.user)
    posts = Post.objects.select_related('author', 'category', 'location')
    return get_object_or_404(posts.filter(conditions), pk=post_id)


def post_detail(request, post_id):
    """Вывести запись и обсуждение."""
    post = visible_post(request, post_id)
    return render_detail(request, post, CommentForm())


def render_detail(request, post, form):
    """Показать комментарии и форму, включая возможные ошибки ввода."""
    return render(request, 'blog/detail.html', {
        'post': post,
        'form': form,
        'comments': post.comments.select_related('author'),
    })


@login_required
def create_post(request):
    """Сохранить публикацию от имени текущего пользователя."""
    form = PostForm(
        request.POST if request.method == 'POST' else None,
        request.FILES or None,
    )
    if form.is_valid():
        form.instance.author = request.user
        form.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_post(request, post_id):
    """Дать автору изменить публикацию, сохранив статус модерации."""
    post = get_object_or_404(Post, pk=post_id)
    if post.author_id != request.user.pk:
        return redirect('blog:post_detail', post_id=post_id)
    form = PostForm(
        request.POST if request.method == 'POST' else None,
        request.FILES or None,
        instance=post,
    )
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, post_id):
    """Удалить свой пост после подтверждения."""
    post = get_object_or_404(Post, pk=post_id, author=request.user)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', username=request.user.username)
    form = PostForm(instance=post)
    return render(request, 'blog/create.html', {'form': form})


@login_required
@require_POST
def add_comment(request, post_id):
    """Добавить комментарий к доступной публикации."""
    post = visible_post(request, post_id)
    form = CommentForm(request.POST)
    if form.is_valid():
        form.instance.post = post
        form.instance.author = request.user
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render_detail(request, post, form)


@login_required
def edit_comment(request, post_id, comment_id):
    """Изменить собственный комментарий под указанным постом."""
    comment = get_object_or_404(
        Comment, pk=comment_id, post_id=post_id, author=request.user,
    )
    form = CommentForm(
        request.POST if request.method == 'POST' else None, instance=comment,
    )
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {
        'form': form, 'comment': comment,
    })


@login_required
def delete_comment(request, post_id, comment_id):
    """Удалить свой комментарий только после подтверждения."""
    comment = get_object_or_404(
        Comment, pk=comment_id, post_id=post_id, author=request.user,
    )
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {'comment': comment})
