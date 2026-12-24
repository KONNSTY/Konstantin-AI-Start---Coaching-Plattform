from django.urls import path

from . import public_views, views

SLUGS = {
    "de": (
        "kurse",
        "buchen",
        "konto",
        "rechtliches",
        "zertifikate",
        "vertraege-kuendigen",
        "vertrag-widerrufen",
    ),
    "en": ("courses", "book", "account", "legal", "certificates", "cancel-contract", "withdraw-contract"),
}


def localized_urls(lang):
    courses, booking, account, legal, certificates, cancel, withdraw = SLUGS[lang]

    def route(pattern, view, name, **kwargs):
        return path(pattern, view, {"lang": lang, **kwargs}, name=name)

    return [
        route("", public_views.home, "home"),
        route(f"{courses}/<slug:slug>/", public_views.course_page, "course"),
        route(f"{booking}/", views.booking, "booking"),
        route(f"{booking}/received/", views.booking_received, "booking_received"),
        route(f"{account}/student/", views.role_login, "student_login", role="student"),
        route(f"{account}/teacher/", views.role_login, "teacher_login", role="teacher"),
        route(f"{account}/access/", views.account_access, "account"),
        route(f"{account}/logout/", views.logout_view, "logout"),
        route(f"{legal}/<slug:document>/", public_views.legal, "legal"),
        route(f"{certificates}/", public_views.certificates, "certificates"),
        route("karrierewege/" if lang == "de" else "career-paths/", public_views.careers, "careers"),
        route(f"{cancel}/", views.notice, "cancel", kind="cancel"),
        route(f"{withdraw}/", views.notice, "withdraw", kind="withdraw"),
        route("contract-receipt/", views.notice_received, "notice_received"),
        route("contract-receipt/download/", views.notice_download, "notice_download"),
        route(f"{booking}/checkout/", views.checkout, "checkout"),
        route(f"{booking}/checkout-return/", views.payment_return, "payment_return"),
    ]
