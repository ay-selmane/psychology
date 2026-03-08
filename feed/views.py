from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator

from .models import Post, Tag
from .forms import PostForm
from accounts.decorators import psychologist_required


# ─── Public views (no login required) ────────────────────────────────────────

def feed_list(request):
    """Public feed — all published posts, optional filter by tag."""
    posts = Post.objects.filter(is_published=True).select_related('author__psychologist_profile')
    tags = Tag.objects.filter(posts__is_published=True).distinct()

    tag_slug = request.GET.get('tag')
    active_tag = None
    if tag_slug:
        active_tag = Tag.objects.filter(name=tag_slug).first()
        if active_tag:
            posts = posts.filter(tags=active_tag)

    paginator = Paginator(posts, 9)
    page = paginator.get_page(request.GET.get('page'))

    return render(request, 'feed/feed_list.html', {
        'page_obj': page,
        'tags': tags,
        'active_tag': active_tag,
    })


def post_detail(request, pk):
    """Public post detail page."""
    post = get_object_or_404(Post, pk=pk, is_published=True)
    return render(request, 'feed/post_detail.html', {'post': post})


# ─── Psychologist-only views ──────────────────────────────────────────────────

@psychologist_required
def post_create(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            form.save()  # triggers tag M2M save
            messages.success(request, 'Post published successfully.')
            return redirect('feed:post_detail', pk=post.pk)
    else:
        form = PostForm()
    return render(request, 'feed/post_form.html', {'form': form, 'action': 'Create'})


@psychologist_required
def post_edit(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    existing_tags = ', '.join(post.tags.values_list('name', flat=True))

    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, 'Post updated.')
            return redirect('feed:post_detail', pk=post.pk)
    else:
        form = PostForm(instance=post, initial={'tag_input': existing_tags})

    return render(request, 'feed/post_form.html', {'form': form, 'action': 'Edit', 'post': post})


@psychologist_required
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    if request.method == 'POST':
        post.delete()
        messages.success(request, 'Post deleted.')
        return redirect('feed:feed_list')
    return render(request, 'feed/post_confirm_delete.html', {'post': post})


@psychologist_required
def my_posts(request):
    """Psychologist's own posts management page."""
    posts = Post.objects.filter(author=request.user)
    return render(request, 'feed/my_posts.html', {'posts': posts})
