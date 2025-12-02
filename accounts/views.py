from django.shortcuts import render, redirect
from .forms import RegisterForm

def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("core:home") # Redirect to home page after success
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {"form": form})
