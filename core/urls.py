from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('start-ascent/', views.start_ascent, name='start_ascent'),
    path('add-concept/', views.add_concept, name='add_concept'),
    path('add-trio/', views.add_trio, name='add_trio'),
    path('add-language/', views.add_language, name='add_language'),
    path('switch-version/', views.switch_version, name='switch_version'),
    path('translate-language-name/', views.translate_language_name, name='translate_language_name'),
    path('get-language-code/', views.get_language_code_from_name, name='get_language_code'),
    # short alias for add-concept
    path('new/', views.add_concept, name='new'),
    # plain-text test endpoint for debugging
    path('create-concept-plain/', views.create_concept_plain, name='create_concept_plain'),
    path('create-concept-probe/', views.create_concept_probe, name='create_concept_probe'),
    path('concept/<int:concept_id>/', views.concept_detail, name='concept_detail'),
]

