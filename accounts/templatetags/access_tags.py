from django import template

from review.views import can_review_content

register = template.Library()


@register.simple_tag
def user_can_review(user):
    """Expose the same least-privilege reviewer policy to shared navigation."""
    return can_review_content(user)
