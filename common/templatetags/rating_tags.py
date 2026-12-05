from django import template

register = template.Library()


@register.filter
def stars(rating):
    if rating is None:
        return ''

    star_rating = '★' * round(rating) + '☆' * (5 - round(rating))
    return star_rating
