from django.contrib import admin
from .models import Concept


@admin.register(Concept)
class ConceptAdmin(admin.ModelAdmin):
	list_display = ("title", "concept_type", "added_by", "added_at")
	search_fields = ("title", "description", "added_by__username")
	list_filter = ("concept_type", "added_at")
