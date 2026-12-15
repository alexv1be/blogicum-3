"""Статичные страницы и ответы на ошибки."""

from django.shortcuts import render
from django.views.generic import TemplateView


class AboutView(TemplateView):
    """Информация о проекте."""

    template_name = 'pages/about.html'


class RulesView(TemplateView):
    """Правила сообщества."""

    template_name = 'pages/rules.html'


def csrf_failure(request, reason=''):
    """Сообщить об ошибке проверки CSRF."""
    return render(request, 'pages/403csrf.html', status=403)


def page_not_found(request, exception):
    """Показать страницу отсутствующего ресурса."""
    return render(request, 'pages/404.html', status=404)


def server_error(request):
    """Показать страницу внутренней ошибки."""
    return render(request, 'pages/500.html', status=500)
