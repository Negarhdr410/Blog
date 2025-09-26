from django import template
from ..models import Post, Comment
from django.db.models import Count, Max, Min
from django.contrib.auth.models import User
from markdown import markdown
from django.utils.safestring import mark_safe
import re

register = template.Library()

@register.simple_tag()
def total_posts():
    return Post.published.count()

@register.simple_tag()
def total_comments():
    return Comment.objects.filter(active=True).count()

@register.simple_tag()
def last_post_date():
    return Post.published.order_by('-publish').first().publish

@register.simple_tag()
def most_popular_posts(count=2):
    return Post.published.annotate(comments_count=Count('comments')).order_by('-comments_count')[:count]

@register.simple_tag()
def most_reading_time():
    return Post.published.aggregate(Max('reading_time')) ['reading_time__max']

@register.simple_tag()
def min_reading_time():
    return Post.published.aggregate(Min('reading_time')) ['reading_time__min']

@register.simple_tag()
def most_active_user():
    return User.objects.annotate(posts_count=Count('user_posts')).order_by('-posts_count').first()

@register.inclusion_tag("partials/latest_posts.html")
def latest_posts(count=3):
    l_posts = Post.objects.order_by("-publish")[:count]
    context = {
        "l_posts": l_posts,
    }

    return context

@register.filter(name="markdown")
def to_markdown(text):
    return mark_safe(markdown(text))

@register.filter()
def censor_words(text):
    words_to_censor = ['khar', 'ahmagh']
    censored_text = text

    for word in words_to_censor:
        pattern = re.compile(re.escape(word), re.IGNORECASE)
        censored_text = pattern.sub('*', censored_text)

    return censored_text