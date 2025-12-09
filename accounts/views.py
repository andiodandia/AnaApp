from django.shortcuts import render, redirect
from .forms import RegisterForm
from django.contrib.auth import login
from django.contrib.auth import views as auth_views
from django.contrib.auth.views import LogoutView


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Auto-login after registration
            login(request, user)
            return redirect_with_lang("core:home") # Redirect to home page after success
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {"form": form})


class LanguagePreservingLogoutView(LogoutView):
    """Custom logout that preserves language preference."""
    
    def get_next_page(self):
        """Override to preserve language in redirect."""
        next_page = super().get_next_page()
        
        # Preserve language preference
        lang = self.request.session.get('language', 'en')
        
        # Store language in a temporary cookie/session before logout
        self.request._preserved_language = lang
        
        return next_page
    
    def dispatch(self, request, *args, **kwargs):
        """Store language before logout, restore after."""
        # Store language before logout
        lang = request.session.get('language', 'en')
        
        # Call parent's dispatch (this will clear the session)
        response = super().dispatch(request, *args, **kwargs)
        
        # Restore language after logout
        request.session['language'] = lang
        request.session.save()
        
        # Add language to redirect URL
        if hasattr(self, 'get_redirect_url') and self.get_redirect_url():
            url = self.get_redirect_url()
            if '?' not in url:
                url += f'?lang={lang}'
            else:
                url += f'&lang={lang}'
            return redirect(url)
        
        return response


def logout_with_lang(request):
    """Custom logout that preserves language preference."""
    # Store language before logout
    lang = request.session.get('language', 'en')
    
    # Perform logout
    from django.contrib.auth import logout
    logout(request)
    
    # Restore language after logout
    request.session['language'] = lang
    request.session.save()
    
    # Redirect with language preserved
    return redirect_with_lang('core:home')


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
        # Get language from session
        lang = request.session.get('language', 'en')
        if '?' not in url:
            url += f'?lang={lang}'
        else:
            url += f'&lang={lang}'
    
    return redirect(url)
