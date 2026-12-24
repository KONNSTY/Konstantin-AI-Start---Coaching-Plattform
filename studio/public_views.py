from django.conf import settings
from django.http import Http404, HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from .career_content import CAREERS
from .content import COURSES, DE, EN
from .legal import LEGAL, OPERATOR
from .payments import display_price
from .presenters import course_data, local_path, page, schema_for


@require_http_methods(["GET", "HEAD"])
def home(request, lang):
    copy = DE if lang == "de" else EN
    plans = [
        dict(hours=hours, title=title, summary=summary, price=display_price(int(hours), lang))
        for hours, title, summary in copy["plans"]
    ]
    return page(
        request,
        lang,
        "home",
        public=True,
        home=True,
        plans=plans,
        courses=[course_data(key, lang) for key in COURSES],
        schema=schema_for(lang),
    )


@require_http_methods(["GET", "HEAD"])
def course_page(request, lang, slug):
    key = next((key for key, data in COURSES.items() if data[lang][1] == slug), None)
    if key is None:
        raise Http404
    course = course_data(key, lang)
    alternate = course_data(key, "en" if lang == "de" else "de")["url"]
    return page(
        request,
        lang,
        "course",
        public=True,
        alternate=alternate,
        course=course,
        title=f"{course['title']} | Konstantin AI Start",
        description=course["summary"],
        courses=[course_data(item, lang) for item in COURSES if item != key],
        schema=schema_for(lang, course),
    )


def legal(request, lang, document):
    if document not in LEGAL[lang]:
        raise Http404
    title = (DE if lang == "de" else EN)["legal"][document]
    return page(
        request,
        lang,
        "legal",
        title=title,
        heading=title,
        document=document,
        sections=LEGAL[lang][document],
        contact_email=settings.CONTACT_EMAIL or OPERATOR["email"],
        alternate=local_path("en" if lang == "de" else "de", "legal", document=document),
    )


@require_http_methods(["GET", "HEAD"])
def careers(request, lang):
    guide = CAREERS[lang]
    fields = [
        dict(title=title, roles=roles, project=project, course=course_data(course, lang))
        for title, roles, project, course in guide["fields"]
    ]
    return page(
        request,
        lang,
        "careers",
        public=True,
        title=f"{guide['title']} | Konstantin AI Start",
        description=guide["description"],
        alternate=local_path("en" if lang == "de" else "de", "careers"),
        guide=guide,
        fields=fields,
    )


def certificates(request, lang):
    german = lang == "de"
    title = "Zertifikate & Weiterbildung" if german else "Certificates & training"
    return page(
        request,
        lang,
        "certificates",
        title=title,
        heading=title,
        public=True,
        alternate=local_path("en" if german else "de", "certificates"),
    )


def robots(request):
    policy = "User-agent: *\nDisallow: /admin/\n" if settings.INDEXABLE else "User-agent: *\nDisallow: /\n"
    if settings.INDEXABLE:
        policy += f"Sitemap: {settings.SITE_URL}/sitemap.xml\n"
    return HttpResponse(policy, content_type="text/plain; charset=utf-8")


def sitemap(request):
    if not settings.INDEXABLE:
        raise Http404
    pairs = [(local_path("de", name), local_path("en", name)) for name in ("home", "certificates", "careers")]
    pairs.extend((course_data(key, "de")["url"], course_data(key, "en")["url"]) for key in COURSES)
    return render(
        request,
        "studio/sitemap.xml",
        {"pairs": pairs, "site_url": settings.SITE_URL},
        content_type="application/xml; charset=utf-8",
    )
