from django.http import JsonResponse
from .models import Poll

def poll_list(request):
    """Return a JSON list of all polls (id and question)."""
    polls = list(Poll.objects.values("id", "question"))
    return JsonResponse({"polls": polls})
