from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import (
    require_http_methods,
    require_POST,
    require_safe,
)

from .catalog import SCENES, SOUNDS
from .forms import MixForm


@require_http_methods(["GET", "POST"])
def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = UserCreationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save(), backend="django.contrib.auth.backends.ModelBackend")
        return redirect("home")
    return render(request, "auth.html", {"form": form, "signup": True})


def mixer(request, mix=None, form=None):
    return render(
        request,
        "studio.html",
        {
            "sounds": SOUNDS,
            "scenes": SCENES,
            "mix": mix,
            "form": form or MixForm(instance=mix),
            "initial": {"scene": mix.scene, "levels": mix.levels} if mix else None,
        },
    )


@require_safe
def home(request):
    return mixer(request)


@login_required
@require_safe
def library(request):
    return render(
        request,
        "library.html",
        {
            "page": Paginator(request.user.mixes.all(), 9).get_page(
                request.GET.get("page")
            )
        },
    )


@login_required
@require_safe
def detail(request, pk):
    return mixer(request, get_object_or_404(request.user.mixes, pk=pk))


@login_required
@require_POST
def save(request, pk=None):
    mix = get_object_or_404(request.user.mixes, pk=pk) if pk else None
    form = MixForm(request.POST, instance=mix)
    if form.is_valid():
        record = form.save(commit=False)
        record.owner = request.user
        record.save()
        messages.success(request, "Mix saved to your library.")
        return redirect("detail", pk=record.pk)
    return mixer(request, mix, form)


@login_required
@require_POST
def remove(request, pk):
    get_object_or_404(request.user.mixes, pk=pk).delete()
    messages.success(request, "Mix deleted.")
    return redirect("library")
