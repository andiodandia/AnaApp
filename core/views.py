from django.shortcuts import render, redirect
from accounts.models import UserProfile
from .models import Concept, Trio, LanguageText
from .forms import ConceptForm, TrioForm
from django.contrib.auth.models import User
import time, secrets
from django.http import HttpResponse, JsonResponse


def get_language(request):
    """Get language from session or URL parameter, with session taking priority."""
    # First check if language is explicitly set in URL (user changed it)
    url_lang = request.GET.get('lang')
    if url_lang and url_lang in ['en', 'es', 'pt']:
        request.session['language'] = url_lang
        return url_lang
    
    # Then check session for stored preference
    session_lang = request.session.get('language')
    if session_lang and session_lang in ['en', 'es', 'pt']:
        return session_lang
    
    # Default to English
    return 'en'


def redirect_with_lang(view_name, *args, **kwargs):
    """Helper to redirect while preserving language preference."""
    from django.urls import reverse
    from django.shortcuts import redirect
    
    # Get the current request from the call stack
    import inspect
    frame = inspect.currentframe().f_back
    request = frame.f_locals.get('request')
    
    url = reverse(view_name, args=args, kwargs=kwargs)
    if request:
        lang = get_language(request)
        if '?' not in url:
            url += f'?lang={lang}'
        else:
            url += f'&lang={lang}'
    
    return redirect(url)


def home(request):
    """Home page showing Trios first, then unlinked Concepts."""
    profile = None
    
    # Get language from session or URL (session takes priority)
    lang = get_language(request)
    
    # Fetch all language texts and create a dictionary
    texts = {}
    for text in LanguageText.objects.all():
        # Get the text in the selected language
        texts[text.key] = getattr(text, lang, text.en)
    
    # Get all Trios (ordered by creation)
    trios = Trio.objects.select_related('since_concept', 'period_concept', 'until_concept').all()
    
    # Get Concepts that are not linked in any Trio (unlinked)
    linked_concept_ids = set()
    for trio in trios:
        linked_concept_ids.add(trio.since_concept.id)
        linked_concept_ids.add(trio.period_concept.id)
        if trio.until_concept:
            linked_concept_ids.add(trio.until_concept.id)
    
    unlinked_concepts = Concept.objects.exclude(id__in=linked_concept_ids)
    
    if request.user.is_authenticated:
        try:
            profile = request.user.profile
        except UserProfile.DoesNotExist:
            profile = UserProfile.objects.create(user=request.user)
    
    return render(request, 'core/home.html', {
        'profile': profile,
        'trios': trios,
        'concepts': unlinked_concepts,
        'texts': texts,
        'current_lang': lang,
    })


def start_ascent(request):
    if request.user.is_authenticated:
        profile = request.user.profile
        profile.ascent += 1
        profile.save()
    return redirect_with_lang('core:home')


def no_ascent(request):
    return redirect_with_lang('core:home')


def add_concept(request):
    """Allow users (authenticated or anonymous) to add a Concept of any type.

    If the user is anonymous, create a lightweight non-login user account.
    """
    if request.method == 'POST':
        form = ConceptForm(request.POST)
        if form.is_valid():
            concept = form.save(commit=False)
            
            if request.user.is_authenticated:
                concept.added_by = request.user
            else:
                # Create a lightweight user for anonymous submitters
                uname = f"anon_{int(time.time())}_{secrets.token_hex(4)}"
                anon = User.objects.create(username=uname)
                anon.set_unusable_password()
                anon.save()
                # Ensure profile exists for the anon user
                try:
                    UserProfile.objects.create(user=anon)
                except Exception:
                    pass
                concept.added_by = anon
            
            concept.save()
            return redirect_with_lang('core:concept_detail', concept_id=concept.id)
    else:
        form = ConceptForm()
    
    # Get language from session or URL (session takes priority)
    lang = get_language(request)
    
    # Fetch all language texts and create a dictionary
    texts = {}
    for text in LanguageText.objects.all():
        texts[text.key] = getattr(text, lang, text.en)

    return render(request, 'core/add_concept.html', {
        'form': form,
        'texts': texts,
        'current_lang': lang,
    })


def add_trio(request):
    """Allow users (authenticated or anonymous) to add a Trio linking Concepts."""
    if request.method == 'POST':
        form = TrioForm(request.POST)
        if form.is_valid():
            trio = form.save(commit=False)
            
            if request.user.is_authenticated:
                trio.added_by = request.user
            else:
                # Create a lightweight user for anonymous submitters
                uname = f"anon_{int(time.time())}_{secrets.token_hex(4)}"
                anon = User.objects.create(username=uname)
                anon.set_unusable_password()
                anon.save()
                try:
                    UserProfile.objects.create(user=anon)
                except Exception:
                    pass
                trio.added_by = anon
            
            # Validate the trio
            is_valid, error_msg = trio.validate()
            if not is_valid:
                form.add_error(None, error_msg)
                return render(request, 'core/add_trio.html', {'form': form})
            
            # Check logical order and show a warning if needed
            is_ok, warning_msg = trio.check_logical_order()
            # For now, we just log the warning; users will vote on correctness later
            if not is_ok:
                pass  # TODO: optionally surface warning in context
            
            trio.save()
            return redirect_with_lang('core:home')
    else:
        form = TrioForm()
    
    return render(request, 'core/add_trio.html', {'form': form})


def concept_detail(request, concept_id):
    """Display a Concept's details."""
    try:
        concept = Concept.objects.get(id=concept_id)
    except Concept.DoesNotExist:
        return redirect_with_lang('core:home')
    
    # Resolve the concept to a concrete value if applicable
    resolved_value = None
    if concept.concept_type == Concept.TYPE_MOMENT:
        resolved_value = concept.resolve_moment()
    elif concept.concept_type == Concept.TYPE_PERIOD:
        resolved_value = concept.resolve_period()
    
    # Get language from session or URL (session takes priority)
    lang = get_language(request)
    
    # Fetch all language texts and create a dictionary
    texts = {}
    for text in LanguageText.objects.all():
        texts[text.key] = getattr(text, lang, text.en)

    context = {
        'concept': concept,
        'resolved_value': resolved_value,
        'texts': texts,
        'current_lang': lang,
    }
    return render(request, 'core/concept_detail.html', context)


def create_concept_plain(request):
    """Small plain-text endpoint for debugging."""
    return HttpResponse('add-concept plain endpoint reachable', content_type='text/plain')


def create_concept_probe(request):
    """Return request metadata as JSON for debugging."""
    meta = request.META
    payload = {
        'PATH_INFO': meta.get('PATH_INFO'),
        'HTTP_HOST': meta.get('HTTP_HOST'),
        'REMOTE_ADDR': meta.get('REMOTE_ADDR'),
    }
    return JsonResponse(payload)


