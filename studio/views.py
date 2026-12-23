from hashlib import sha256

from django.conf import settings
from django.contrib.auth import login, logout
from django.core.cache import cache
from django.http import Http404, HttpResponse
from django.shortcuts import redirect
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST

from .content import DE, EN
from .forms import LessonForm, NoticeForm, RoleLoginForm
from .models import ContractNotice, LessonRequest
from .notices import receipt, send_confirmation
from .payments import CheckoutUnavailable, display_price, providers, start_checkout
from .presenters import local_path, page


def limited(request, action, threshold, window):
    address = request.META.get("REMOTE_ADDR", "unknown")
    key = f"{action}:{sha256(address.encode()).hexdigest()}"
    if cache.add(key, 1, window):
        return False
    try:
        return cache.incr(key) > threshold
    except ValueError:
        cache.add(key, 1, window)
        return False


def form_page(request, lang, title, form=None, **context):
    return page(request, lang, "form", title=title, heading=title, form=form, **context)


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
def booking(request, lang):
    german = lang == "de"
    title = "Buche deine erste Stunde" if german else "Book your first lesson"
    initial = {key: request.GET.get(key, "open") for key in ("course", "hours")}
    form = LessonForm(data=request.POST if request.method == "POST" else None, lang=lang, initial=initial)
    if request.method == "POST" and form.is_valid():
        if not limited(request, "lesson", 10, 600):
            LessonRequest.objects.create(**form.cleaned_data, language=lang)
            request.session["lesson_received"] = True
            return redirect(local_path(lang, "booking_received"))
        form.add_error(None, "Bitte versuche es später erneut." if german else "Please try again later.")
    sandbox = [
        {"hours": hours, "price": display_price(hours, lang), "providers": providers(hours)}
        for hours in (4, 8, 12)
        if providers(hours)
    ]
    return form_page(
        request,
        lang,
        title,
        form,
        sandbox=sandbox,
        booking_form=True,
        alternate=local_path("en" if german else "de", "booking"),
        intro=(
            "Erzähl mir, was du lernen willst. Ich melde mich mit einem Terminvorschlag. "
            "Bei der Anfrage entstehen keine Kosten."
            if german
            else "Tell me what you want to learn. I’ll reply with a suggested time. Enquiries are free."
        ),
        action=DE["request"] if german else EN["request"],
    )


@never_cache
def booking_received(request, lang):
    if not request.session.get("lesson_received"):
        return redirect(local_path(lang, "booking"))
    german = lang == "de"
    return form_page(
        request,
        lang,
        "Anfrage angekommen" if german else "Enquiry received",
        intro="Ich melde mich per E-Mail bei dir." if german else "I’ll get back to you by email.",
    )


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
def role_login(request, lang, role):
    german = lang == "de"
    copy = DE if german else EN
    title = copy[role]
    if request.user.is_authenticated and request.user.groups.filter(name=role).exists():
        return redirect(local_path(lang, "account"))
    posting = request.method == "POST"
    if posting and limited(request, "login", 12, 600):
        form = RoleLoginForm(request, role=role, lang=lang)
        return form_page(
            request,
            lang,
            title,
            form,
            action="Login",
            intro="Zu viele Anmeldeversuche." if german else "Too many attempts. Try again later.",
        )
    form = RoleLoginForm(request, data=request.POST if posting else None, role=role, lang=lang)
    if posting and form.is_valid():
        login(request, form.get_user())
        return redirect(local_path(lang, "account"))
    return form_page(
        request,
        lang,
        title,
        form,
        action="Anmelden" if german else "Sign in",
        alternate=local_path("en" if german else "de", f"{role}_login"),
        intro="Zugangsdaten erhältst du von Paul Konstantin Regler."
        if german
        else "Paul Konstantin Regler supplies your login details.",
    )


@never_cache
def account_access(request, lang):
    if (
        not request.user.is_authenticated
        or not request.user.groups.filter(name__in=("teacher", "student")).exists()
    ):
        return redirect(local_path(lang, "student_login"))
    german = lang == "de"
    return form_page(
        request,
        lang,
        "Du bist angemeldet" if german else "You’re signed in",
        account=True,
        intro="Dein Zugang ist eingerichtet. Der Lernbereich folgt."
        if german
        else "Your login is set up. The learning area is coming later.",
    )


@require_POST
def logout_view(request, lang):
    logout(request)
    return redirect(local_path(lang, "home"))


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
def notice(request, lang, kind):
    german = lang == "de"
    title = (DE if german else EN)[kind]
    form = NoticeForm(data=request.POST if request.method == "POST" else None, lang=lang, kind=kind)
    if request.method == "POST" and form.is_valid():
        record = ContractNotice.objects.create(**form.cleaned_data, kind=kind, language=lang)
        request.session["contract_receipt"] = str(record.reference)
        if settings.EMAIL_BACKEND != "django.core.mail.backends.console.EmailBackend":
            send_confirmation(record)
        return redirect(local_path(lang, "notice_received"))
    action = (
        ("Widerruf bestätigen" if german else "Confirm withdrawal")
        if kind == "withdraw"
        else ("Jetzt kündigen" if german else "Cancel now")
    )
    return form_page(
        request,
        lang,
        title,
        form,
        action=action,
        notice_kind=kind,
        alternate=local_path("en" if german else "de", kind),
        intro="Du kannst die Erklärung ohne Anmeldung abgeben."
        if german
        else "You can submit this without signing in.",
    )


def active_notice(request):
    reference = request.session.get("contract_receipt")
    if not reference:
        raise Http404
    record = ContractNotice.objects.filter(reference=reference).first()
    if record is None:
        raise Http404
    return record


@never_cache
def notice_received(request, lang):
    record = active_notice(request)
    german = lang == "de"
    status = (
        ("Die E-Mail-Bestätigung wurde versandt." if german else "Your confirmation email was sent.")
        if record.confirmation_sent_at
        else ("Lade deine Eingangsbestätigung direkt herunter." if german else "Download your receipt below.")
    )
    return form_page(
        request,
        lang,
        "Erklärung eingegangen" if german else "Notice received",
        intro=status,
        receipt_reference=record.reference,
        received_date=timezone.localtime(record.created_at),
    )


@never_cache
def notice_download(request, lang):
    record = active_notice(request)
    response = HttpResponse(receipt(record), content_type="text/plain; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="konstantin-ai-start-{record.reference}.txt"'
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response


@never_cache
@require_POST
def checkout(request, lang):
    german = lang == "de"
    hours = {"4": 4, "8": 8, "12": 12}.get(request.POST.get("hours"))
    provider = request.POST.get("provider")
    try:
        if request.POST.get("adult") != "yes" or hours is None or limited(request, "checkout", 8, 600):
            raise CheckoutUnavailable
        return redirect(start_checkout(request, provider, hours, lang))
    except CheckoutUnavailable:
        return form_page(
            request,
            lang,
            "Checkout nicht verfügbar" if german else "Checkout unavailable",
            intro="Du kannst trotzdem eine Stunde anfragen." if german else "You can still request a lesson.",
        )


@never_cache
def payment_return(request, lang):
    german = lang == "de"
    return form_page(
        request,
        lang,
        "Zurück vom Testcheckout" if german else "Back from test checkout",
        intro="Dieser Rücksprung bestätigt keine Zahlung oder Buchung."
        if german
        else "Returning here does not confirm a payment or booking.",
    )
