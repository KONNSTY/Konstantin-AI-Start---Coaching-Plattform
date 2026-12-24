from django.conf import settings
from django.shortcuts import render
from django.templatetags.static import static
from django.urls import reverse
from django.utils.html import json_script

from .content import COURSES, DE, EN, LINKS
from .legal import OPERATOR


def local_path(lang, name, **kwargs):
    return reverse(f"{lang}:{name}", kwargs=kwargs or None)


def course_data(key, lang):
    data = COURSES[key]
    title, slug, summary, intro, topics = data[lang]
    image, width, height = data.get("image", (f"{key}.webp", 494, 615))
    return dict(
        key=key,
        tag=data["tag"],
        title=title,
        slug=slug,
        summary=summary,
        notice=data.get("notice", {}).get(lang, ""),
        intro=intro,
        topics=topics,
        work_examples=data["work_examples"][lang],
        url=local_path(lang, "course", slug=slug),
        image=f"studio/images/{image}",
        image_width=width,
        image_height=height,
    )


def page(request, lang, template, *, title="", description="", public=False, alternate="", **context):
    alternate_lang = "en" if lang == "de" else "de"
    if not public:
        request.private_page = True
    copy = DE if lang == "de" else EN
    paths = {
        name: local_path(lang, name)
        for name in (
            "home",
            "booking",
            "student_login",
            "teacher_login",
            "logout",
            "cancel",
            "withdraw",
            "certificates",
            "careers",
            "checkout",
            "notice_download",
        )
    }
    paths["legal"] = [
        (label, local_path(lang, "legal", document=key)) for key, label in copy["legal"].items()
    ]
    return render(
        request,
        f"studio/{template}.html",
        {
            "lang": lang,
            "other_lang": alternate_lang,
            "copy": copy,
            "paths": paths,
            "links": {**LINKS, "devforge": settings.DEVFORGE_URL or LINKS["devforge"]},
            "title": title or copy["home_title"],
            "description": description or copy["description"],
            "switch_url": alternate or local_path(alternate_lang, "home"),
            "canonical": settings.SITE_URL + request.path if settings.SITE_URL and public else "",
            "site_url": settings.SITE_URL,
            "operator": OPERATOR,
            "session_minutes": settings.SESSION_MINUTES,
            **context,
        },
    )


def schema_for(lang, course=None):
    if not settings.SITE_URL:
        return ""
    base = settings.SITE_URL
    copy = DE if lang == "de" else EN
    provider = {
        "@type": "Person",
        "@id": base + "/#konstantin",
        "name": "Paul Konstantin Regler",
        "image": base + static("studio/images/paul-konstantin-regler-720.jpg"),
        "jobTitle": "Full-stack developer and AI tutor",
        "sameAs": [LINKS[key] for key in ("linkedin", "github", "company")],
    }
    website = {
        "@type": "WebSite",
        "@id": base + "/#site",
        "url": base + "/",
        "name": "Konstantin AI Start",
        "inLanguage": ["de", "en"],
        "publisher": {"@id": provider["@id"]},
    }
    service = {
        "@type": "Service",
        "name": course["title"] if course else "Konstantin AI Start",
        "description": course["summary"] if course else copy["description"],
        "url": base + (course["url"] if course else local_path(lang, "home")),
        "provider": {"@id": provider["@id"]},
        "areaServed": {"@type": "Country", "name": "Germany"},
        "availableChannel": {"@type": "ServiceChannel", "availableLanguage": ["de", "en"]},
    }
    # Django escapes angle brackets in JSON script data.
    data = {"@context": "https://schema.org", "@graph": [provider, website, service]}
    return json_script(data).replace('type="application/json"', 'type="application/ld+json"')
