from django.shortcuts import render, redirect
from accounts.models import UserProfile
from .models import Concept, Trio, Translation
from .forms import ConceptForm, TrioForm
from django.contrib.auth.models import User
import time, secrets
from django.http import HttpResponse, JsonResponse
from deep_translator import GoogleTranslator


def home(request):
    """Home page showing Trios first, then unlinked Concepts."""
    profile = None
    
    # Get language from query parameter (default: 'en')
    lang = request.GET.get('lang', 'en')
    
    # Fetch all translations for the selected language
    texts = {}
    for trans in Translation.objects.filter(ln=lang):
        texts[trans.code] = trans.text
    
    # Fetch available languages
    # We assume any code starting with 'langname_' represents a language
    available_langs = []
    lang_codes = Translation.objects.filter(code__startswith='langname_').values_list('code', flat=True).distinct()
    
    for code in lang_codes:
        ln_code = code.replace('langname_', '')
        # Get the name of this language in the CURRENT language
        name_trans = Translation.objects.filter(code=code, ln=lang).first()
        # Fallback to English or the code itself
        if not name_trans:
            name_trans = Translation.objects.filter(code=code, ln='en').first()
        
        name = name_trans.text if name_trans else ln_code
        available_langs.append({'code': ln_code, 'name': name})
    
    # Sort languages by name
    available_langs.sort(key=lambda x: x['name'])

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
        'available_langs': available_langs,
    })

# ... (start_ascent, add_concept, add_trio, concept_detail, create_concept_probe, create_concept_plain remain unchanged) ...

def add_language(request):
    """Add a new language to the system."""
    lang = request.GET.get('lang', 'en')
    
    # Fetch all translations for display
    texts = {}
    for trans in Translation.objects.filter(ln=lang):
        texts[trans.code] = trans.text
    
    if request.method == 'POST':
        if 'translate' in request.POST:
            # User clicked Translate button
            new_lang_name = request.POST.get('language_name', '').strip()
            if new_lang_name:
                # Get all unique language codes (en, es, pt, etc.)
                # We can find them by looking at 'ln' column
                existing_lns = Translation.objects.values_list('ln', flat=True).distinct()
                
                # Mock translation: just return the language name variants for now
                translations_preview = {}
                for ln in existing_lns:
                    # Get the display name of the language 'ln' in the current language 'lang'
                    # e.g. if ln='es' and lang='en', get 'Spanish'
                    lang_code_key = 'langname_' + ln
                    lang_display_trans = Translation.objects.filter(code=lang_code_key, ln=lang).first()
                    lang_display = lang_display_trans.text if lang_display_trans else ln

                    translations_preview[ln] = {
                        'display': lang_display,
                        'translation': new_lang_name, # Mock translation
                        'author': 'Google'
                    }
                
                return render(request, 'core/add_language.html', {
                    'texts': texts,
                    'current_lang': lang,
                    'new_lang_name': new_lang_name,
                    'translations_preview': translations_preview,
                    'show_preview': True,
                })
        
        elif 'submit' in request.POST:
            # User clicked OK - save the new language
            new_lang_name = request.POST.get('new_lang_name', '').strip()
            # Simple logic to get a code from the name (first 2 chars)
            new_lang_code = new_lang_name[:2].lower()
            
            if new_lang_name and new_lang_code:
                # 1. Add the new language NAME translations (langname_{new_code})
                # We iterate over existing languages (en, es, pt) and save the translation provided by user
                existing_lns = Translation.objects.values_list('ln', flat=True).distinct()
                
                new_key = 'langname_' + new_lang_code
                
                for ln in existing_lns:
                    translation_text = request.POST.get('translation_' + ln, '')
                    if translation_text:
                         Translation.objects.update_or_create(
                            code=new_key,
                            ln=ln,
                            defaults={
                                'text': translation_text,
                                'author': request.user.username if request.user.is_authenticated else 'Anonymous'
                            }
                        )
                
                # 2. Also add the name of the new language IN the new language itself (e.g. Deutsch in de)
                # We assume the user input (new_lang_name) is in the current language.
                # Ideally we ask the user for the name in the new language too.
                # For now, we'll use the input name or the one for the current language.
                # Let's use the one for the current language as a fallback.
                current_lang_translation = request.POST.get('translation_' + lang, new_lang_name)
                Translation.objects.update_or_create(
                    code=new_key,
                    ln=new_lang_code,
                    defaults={
                        'text': current_lang_translation,
                        'author': request.user.username if request.user.is_authenticated else 'Anonymous'
                    }
                )

                # 3. Populate content for the new language?
                # The user didn't explicitly ask for this, but without it the site is empty.
                # We will NOT do it for now to strictly follow instructions.
                
                return redirect('/?lang=' + new_lang_code)
    
    return render(request, 'core/add_language.html', {
        'texts': texts,
        'current_lang': lang,
        'show_preview': False,
    })


def start_ascent(request):
    """Handle the 'Do you want to start earning ascent?' prompt."""
    # Placeholder for ascent logic
    return redirect('core:home')


def add_concept(request):
    """Allow users (authenticated or anonymous) to add a Concept."""
    # Get language parameter (default: 'en')
    lang = request.GET.get('lang', 'en')
    
    if request.method == 'POST':
        form = ConceptForm(request.POST)
        if form.is_valid():
            concept = form.save(commit=False)
            
            # Associate with the current user if authenticated
            if request.user.is_authenticated:
                concept.added_by = request.user
            else:
                # Create a lightweight user for anonymous submitters
                uname = 'anon_' + str(int(time.time())) + '_' + secrets.token_hex(4)
                anon = User.objects.create(username=uname)
                anon.set_unusable_password()
                anon.save()
                # Optionally create a UserProfile (since signal might not fire)
                try:
                    UserProfile.objects.create(user=anon)
                except Exception:
                    pass  # If profile creation fails, ignore
                concept.added_by = anon
            
            concept.save()
            return redirect('/?lang=' + lang)
    else:
        form = ConceptForm()
    
    # Fetch all translations for the selected language
    texts = {}
    for trans in Translation.objects.filter(ln=lang):
        texts[trans.code] = trans.text
    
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
                uname = 'anon_' + str(int(time.time())) + '_' + secrets.token_hex(4)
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
            if not is_ok:
                form.add_error(None, 'Warning: ' + warning_msg)
                return render(request, 'core/add_trio.html', {'form': form})
            
            trio.save()
            return redirect('core:home')
    else:
        form = TrioForm()
    
    return render(request, 'core/add_trio.html', {'form': form})


def concept_detail(request, concept_id):
    """Display detailed information about a Concept."""
    concept = Concept.objects.get(id=concept_id)
    return render(request, 'core/concept_detail.html', {'concept': concept})


def create_concept_probe(request):
    """Probe view to test creation of concepts."""
    concept = Concept.objects.create(
        title='Test Concept Probe',
        description='This is a probe concept to test creation.',
        concept_type=Concept.TYPE_INTEGER,
        value=42
    )
    msg = 'Probe Concept Created: ' + str(concept.id) + ' - ' + concept.title
    return HttpResponse(msg)


def create_concept_plain(request):
    """Plain-text debugging endpoint to check request metadata."""
    meta = request.META
    payload = {
        'method': request.method,
        'path': request.path,
        'GET_params': dict(request.GET),
        'POST_params': dict(request.POST),
        'CONTENT_TYPE': meta.get('CONTENT_TYPE'),
        'REQUEST_METHOD': meta.get('REQUEST_METHOD'),
        'PATH_INFO': meta.get('PATH_INFO'),
        'HTTP_HOST': meta.get('HTTP_HOST'),
        'REMOTE_ADDR': meta.get('REMOTE_ADDR'),
    }
    return JsonResponse(payload)


def add_language(request):
    """Add a new language to the system."""
    lang = request.GET.get('lang', 'en')
    
    # Fetch all translations for display
    texts = {}
    for trans in Translation.objects.filter(ln=lang):
        texts[trans.code] = trans.text
    
    # Get all existing language codes
    existing_lns = list(Translation.objects.values_list('ln', flat=True).distinct())
    
    # Build language list with display names
    languages_list = []
    for ln in existing_lns:
        lang_code_key = 'langname_' + ln
        lang_display_trans = Translation.objects.filter(code=lang_code_key, ln=lang).first()
        lang_display = lang_display_trans.text if lang_display_trans else ln
        languages_list.append({'code': ln, 'display': lang_display})
    
    if request.method == 'POST':
        if 'submit' in request.POST:
            # User clicked final submit - save the new language
            new_lang_name = request.POST.get('new_lang_name', '').strip()
            new_lang_code = new_lang_name[:2].lower()
            
            if new_lang_name and new_lang_code:
                new_key = 'langname_' + new_lang_code
                
                for ln in existing_lns:
                    translation_text = request.POST.get('translation_' + ln, '')
                    if translation_text:
                         Translation.objects.update_or_create(
                            code=new_key,
                            ln=ln,
                            defaults={
                                'text': translation_text,
                                'author': request.user.username if request.user.is_authenticated else 'Anonymous'
                            }
                        )
                
                # Also add the name of the new language IN the new language itself
                Translation.objects.update_or_create(
                    code=new_key,
                    ln=new_lang_code,
                    defaults={
                        'text': new_lang_name,
                        'author': request.user.username if request.user.is_authenticated else 'Anonymous'
                    }
                )
                
                # Translate all existing content to the new language
                all_codes = Translation.objects.values_list('code', flat=True).distinct()
                
                new_translations = []
                for code in all_codes:
                    if code.startswith('langname_'):
                        continue
                        
                    # Check if translation already exists
                    if Translation.objects.filter(code=code, ln=new_lang_code).exists():
                        continue
                        
                    source_trans = Translation.objects.filter(code=code, ln='en').first()
                    if source_trans:
                        try:
                            translated = GoogleTranslator(source='en', target=new_lang_code).translate(source_trans.text)
                            new_translations.append(Translation(
                                code=code,
                                ln=new_lang_code,
                                text=translated,
                                author='Google'
                            ))
                        except Exception:
                            new_translations.append(Translation(
                                code=code,
                                ln=new_lang_code,
                                text=source_trans.text,
                                author='System'
                            ))
                
                if new_translations:
                    Translation.objects.bulk_create(new_translations, ignore_conflicts=True)
                
                return redirect('/?lang=' + lang)
    
    return render(request, 'core/add_language.html', {
        'texts': texts,
        'current_lang': lang,
        'languages_list': languages_list,
    })


def translate_language_name(request):
    """AJAX endpoint to translate a language name."""
    if request.method == 'POST':
        import json
        import time
        data = json.loads(request.body)
        new_lang_name = data.get('language_name', '').strip()
        target_lang = data.get('target_lang', 'en')
        source_lang = data.get('source_lang', 'en')
        
        if new_lang_name and target_lang:
            # Try up to 10 times
            max_attempts = 10
            for attempt in range(max_attempts):
                try:
                    translated = GoogleTranslator(source=source_lang, target=target_lang).translate(new_lang_name)
                    return JsonResponse({
                        'success': True,
                        'translation': translated,
                        'author': 'Google'
                    })
                except Exception as e:
                    if attempt < max_attempts - 1:
                        time.sleep(0.5)  # Wait half second before retry
                        continue
                    else:
                        # All attempts failed - try to get English translation as fallback
                        english_translation = new_lang_name
                        if target_lang != 'en' and source_lang != 'en':
                            try:
                                english_translation = GoogleTranslator(source=source_lang, target='en').translate(new_lang_name)
                            except:
                                pass
                        
                        return JsonResponse({
                            'success': False,
                            'translation': english_translation,
                            'author': 'Failed10Times',
                            'error': str(e)
                        })
        
    return JsonResponse({'success': False, 'error': 'Invalid request'})
