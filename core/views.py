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
    # Get all distinct language codes from the 'ln' column (these are the actual available languages)
    available_langs = []
    lang_codes = Translation.objects.values_list('ln', flat=True).distinct()
    
    for ln_code in lang_codes:
        # Get the name of this language in the CURRENT language
        code_key = f'langname_{ln_code}'
        name_trans = Translation.objects.filter(code=code_key, ln=lang).first()
        # Fallback to English or the code itself
        if not name_trans:
            name_trans = Translation.objects.filter(code=code_key, ln='en').first()
        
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
        'available_versions': ['v0.0', 'v1.0'],  # Admin can see version options
        'current_version': profile.app_version if profile else 'v1.0',
    })

def switch_version(request):
    """Switch app version for current user."""
    if not request.user.is_authenticated:
        return redirect('core:home')
    
    version = request.GET.get('version', 'v1.0')
    lang = request.GET.get('lang', 'en')
    
    # Update user's version preference
    try:
        profile = request.user.profile
        profile.app_version = version
        profile.save()
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user, app_version=version)
    
    return redirect(f'/?lang={lang}')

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
            new_lang_code = request.POST.get('new_lang_code', '').strip()
            
            # Fallback if code not provided
            if not new_lang_code:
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
            # Check casing of input
            is_title_case = new_lang_name and new_lang_name[0].isupper()
            
            # Try up to 10 times
            max_attempts = 10
            for attempt in range(max_attempts):
                try:
                    translated = GoogleTranslator(source=source_lang, target=target_lang).translate(new_lang_name)
                    
                    # Always apply Title Case
                    translated = ' '.join(word.capitalize() for word in translated.split())
                    
                    # Fix: Capitalize country names in parentheses
                    # Google Translator often lowercases them: "(bélgica)" → "(Bélgica)"
                    # Must be done AFTER title casing because capitalize() lowercases the rest of the word!
                    import re
                    translated = re.sub(
                        r'\((.)',
                        lambda m: f'({m.group(1).upper()}',
                        translated
                    )
                    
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
                                # Apply Title Case to fallback too
                                english_translation = ' '.join(word.capitalize() for word in english_translation.split())
                            except:
                                pass
                        
                        return JsonResponse({
                            'success': False,
                            'translation': english_translation,
                            'author': 'Failed10Times',
                            'error': str(e)
                        })
        
    return JsonResponse({'success': False, 'error': 'Invalid request'})


def get_language_code_from_name(request):
    import json
    import langcodes
    if request.method == 'POST':
        data = json.loads(request.body)
        language_name = data.get('language_name', '').strip()
        source_lang = data.get('source_lang', 'en')
        if not language_name:
            return JsonResponse({'success': False, 'error': 'No language name'})
        english_name = language_name
        if source_lang != 'en':
            try:
                english_name = GoogleTranslator(source=source_lang, target='en').translate(language_name)
            except:
                pass
        
        # FIRST: Check if this might be a nationality/country-based query
        # Fetch countries data to check demonyms (nationalities)
        import pycountry
        import requests
        candidates = []
        search_term = english_name.lower()
        country_matches = []
        
        try:
            # Cache the countries data 
            if not hasattr(get_language_code_from_name, '_countries_data'):
                response = requests.get(
                    'https://raw.githubusercontent.com/mledoze/countries/master/countries.json',
                    timeout=5
                )
                get_language_code_from_name._countries_data = response.json()
            
            countries_data = get_language_code_from_name._countries_data
            
            # Search for countries by demonym (nationality) OR country name
            for country_info in countries_data:
                # Check country name
                country_name = country_info.get('name', {}).get('common', '').lower()
                if search_term in country_name or country_name in search_term:
                    # Get the pycountry object for this country
                    country_code = country_info.get('cca2')
                    if country_code:
                        try:
                            country_obj = pycountry.countries.get(alpha_2=country_code)
                            if country_obj and country_obj not in country_matches:
                                country_matches.append(country_obj)
                        except:
                            pass
                
                #Check demonyms (nationalities) in English
                demonyms = country_info.get('demonyms', {})
                eng_demonyms = demonyms.get('eng', {})
                for gender_key in ['m', 'f']:
                    demonym = eng_demonyms.get(gender_key, '').lower()
                    if demonym and search_term == demonym:
                        # Exact match on nationality!
                        country_code = country_info.get('cca2')
                        if country_code:
                            try:
                                country_obj = pycountry.countries.get(alpha_2=country_code)
                                if country_obj and country_obj not in country_matches:
                                    country_matches.append(country_obj)
                            except:
                                pass
        except Exception as e:
            print(f"DEBUG: Error fetching countries for nationality matching: {e}")
            pass
        
        print(f"DEBUG: english_name={english_name}, country_matches={[c.name for c in country_matches]}")
        
        # If we found country matches, DON'T try langcodes - go straight to returning candidates
        if not country_matches:
            # No country match - try langcodes.find() for regular language names
            try:
                lang = langcodes.find(english_name)
                
                # User wants ISO 639-3 (3 letters) for base languages
                # But wants to keep regions like pt-BR
                if lang.region:
                    code = lang.to_tag() # e.g. pt-BR
                else:
                    code = lang.to_alpha3() # e.g. ces, nld
                    
                if lang.language:
                    return JsonResponse({'success': True, 'code': code, 'english_name': english_name})
            except:
                pass
        
        
        
        
        # If we found matching countries, return their actual spoken languages
        if country_matches:
            # Fetch authoritative language data from mledoze/countries (ISO 3166-1 standard)
            # This includes ALL official languages for every country, even rare ones
            import requests
            import json
            
            try:
                # Cache the data in memory for performance (could also use Django cache)
                if not hasattr(get_language_code_from_name, '_countries_data'):
                    response = requests.get(
                        'https://raw.githubusercontent.com/mledoze/countries/master/countries.json',
                        timeout=5
                    )
                    get_language_code_from_name._countries_data = response.json()
                
                countries_data = get_language_code_from_name._countries_data
                
                for country in country_matches:
                    country_code = country.alpha_2
                    
                    # Find this country in the data
                    country_info = next((c for c in countries_data if c.get('cca2') == country_code), None)
                    
                    if country_info and 'languages' in country_info:
                        # Get all language codes for this country
                        for lang_iso3, lang_name_english in country_info['languages'].items():
                            # The data uses ISO 639-3 codes, we need ISO 639-1 for BCP 47
                            # Try to convert to 2-letter code if possible
                            try:
                                # Try to find the language by ISO 639-3 code
                                lang_obj = pycountry.languages.get(alpha_3=lang_iso3)
                                if lang_obj and hasattr(lang_obj, 'alpha_2'):
                                    lang_code = lang_obj.alpha_2
                                else:
                                    # No 2-letter code, use the 3-letter one
                                    lang_code = lang_iso3
                            except:
                                # Fallback to using the 3-letter code
                                lang_code = lang_iso3
                            
                            bcp_tag = f"{lang_code}-{country_code}"
                            try:
                                lang_tag = langcodes.get(bcp_tag)
                                # Fix capitalization: properly title-case the country name
                                display_name = lang_tag.display_name('en')
                                # Replace lowercase country name with proper Title Case
                                if country.name.lower() in display_name.lower():
                                    # Find the country name part and replace with Title Case
                                    display_name = display_name.replace(
                                        country.name.lower(),
                                        country.name
                                    ).replace(
                                        country.name.lower().capitalize(),
                                        country.name
                                    )
                                candidates.append({'name': display_name, 'code': bcp_tag})
                            except:
                                # Fallback: create display name manually
                                display_name = f"{lang_name_english} ({country.name})"
                                candidates.append({'name': display_name, 'code': bcp_tag})
            
            except Exception as e:
                # Fallback: if fetching fails, return empty
                print(f"Error fetching country language data: {e}")
                pass
        
        # Also search in languages directly if no candidates yet
        if not candidates:
            for lang in pycountry.languages:
                if hasattr(lang, 'name') and search_term in lang.name.lower():
                    # Filter out Sign Language
                    if 'sign language' in lang.name.lower():
                        continue
                        
                    candidates.append({'name': lang.name, 'code': getattr(lang, 'alpha_2', getattr(lang, 'alpha_3', ''))})
        
        # Filter candidates with valid codes and limit to top 10
        valid_candidates = [c for c in candidates if c.get('code')][:10]
        
        # Translate candidate names to source_lang
        if valid_candidates and source_lang != 'en':
            try:
                # Batch translate would be better but we'll do loop for now (max 10)
                translator = GoogleTranslator(source='en', target=source_lang)
                
                # Check casing of input
                is_title_case = language_name and language_name[0].isupper()
                
                for c in valid_candidates:
                    translated_name = translator.translate(c['name'])
                    
                    # Always apply Title Case
                    translated_name = ' '.join(word.capitalize() for word in translated_name.split())
                    
                    # Fix: Capitalize country names in parentheses
                    # Google Translator often lowercases them: "(bélgica)" → "(Bélgica)"
                    # Must be done AFTER title casing because capitalize() lowercases the rest of the word!
                    import re
                    translated_name = re.sub(
                        r'\((.)',
                        lambda m: f'({m.group(1).upper()}',
                        translated_name
                    )
                    
                    c['name'] = translated_name
            except:
                pass

        if len(valid_candidates) == 1:
            # Single match found - auto-correct
            c = valid_candidates[0]
            return JsonResponse({
                'success': True,
                'code': c['code'],
                'english_name': english_name,
                'corrected_name': c['name']
            })
        
        if valid_candidates:
             return JsonResponse({
                'success': False, 
                'error': 'Ambiguous language',
                'candidates': valid_candidates,
                'english_name': english_name
            })
            
        return JsonResponse({
            'success': False,             'error': 'Could not find standard code',
            'english_name': english_name
        })
    return JsonResponse({'success': False, 'error': 'Invalid request'})
