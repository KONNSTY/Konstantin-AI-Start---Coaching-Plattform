from unittest.mock import patch

from django.contrib.auth.models import Group, User
from django.contrib.staticfiles import finders
from django.core import mail
from django.core.cache import cache
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .content import COURSES
from .models import ContractNotice, LessonRequest
from .payments import CheckoutUnavailable, start_checkout


class StudioTestCase(TestCase):
    def setUp(self):
        cache.clear()


class PublicSiteTests(StudioTestCase):
    def test_both_locales_render_all_public_pages(self):
        for lang, course_slug in [("de", "ki-softwareentwicklung"), ("en", "ai-software-development")]:
            for route, kwargs in (
                ("home", {}),
                ("course", {"slug": course_slug}),
                ("certificates", {}),
                ("careers", {}),
                ("booking", {}),
                ("legal", {"document": "privacy"}),
            ):
                with self.subTest(lang=lang, route=route):
                    response = self.client.get(reverse(f"{lang}:{route}", kwargs=kwargs))
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.headers["Content-Language"], lang)
                    self.assertContains(response, f'<html lang="{lang}">')
                    self.assertIn("frame-ancestors 'none'", response.headers["Content-Security-Policy"])
                    self.assertEqual(response.headers["X-Robots-Tag"], "noindex, nofollow")

    @override_settings(SITE_URL="https://academy.example", INDEXABLE=True)
    def test_new_courses_are_available_in_both_languages(self):
        sitemap = self.client.get("/sitemap.xml")
        for lang, alternate in (("de", "en"), ("en", "de")):
            home = self.client.get(reverse(f"{lang}:home"))
            self.assertContains(home, 'class="course-card course-', count=5)
            for key in ("creative", "office"):
                course = COURSES[key]
                title, slug = course[lang][:2]
                url = reverse(f"{lang}:course", kwargs={"slug": slug})
                alternate_url = reverse(f"{alternate}:course", kwargs={"slug": course[alternate][1]})
                with self.subTest(lang=lang, course=key):
                    self.assertContains(home, title)
                    self.assertContains(home, url)
                    response = self.client.get(url)
                    self.assertContains(response, title)
                    self.assertContains(response, alternate_url)
                    self.assertContains(response, f"?course={key}")
                    self.assertContains(sitemap, url)
                    self.assertIsNotNone(finders.find(f"studio/images/{course['image'][0]}"))
                    booking = self.client.get(reverse(f"{lang}:booking"), {"course": key})
                    self.assertContains(booking, f'<option value="{key}" selected>')
                    if key == "office":
                        for page in (home, response, booking):
                            self.assertContains(page, course["notice"][lang])

    def test_career_guide_has_fields_courses_faq_and_locale_switch(self):
        for lang, alternate in (("de", "en"), ("en", "de")):
            route = reverse(f"{lang}:careers")
            response = self.client.get(route)
            self.assertContains(response, 'class="career-field-card"', count=9)
            self.assertContains(response, 'name="career-faq"', count=6)
            self.assertContains(response, reverse(f"{alternate}:careers"))
            self.assertContains(response, "Digital Marketing Specialist")
            self.assertContains(self.client.get(reverse(f"{lang}:home")), route)

    def test_certificate_gallery_has_original_images_and_verification_links(self):
        certificates = {
            "claude-code": "89NXYNC2WMOK",
            "google-prompts": "I63P7RD7ON84",
            "azure-generative-ai": "GELVLSLDGMVP",
        }
        for lang in ("de", "en"):
            response = self.client.get(reverse(f"{lang}:certificates"))
            self.assertContains(response, 'class="certificate-card"', count=3)
            for image_name, credential_id in certificates.items():
                path = f"studio/images/certificates/{image_name}.png"
                self.assertIsNotNone(finders.find(path))
                self.assertContains(response, path)
                self.assertContains(response, f"/accomplishments/verify/{credential_id}")

    @override_settings(SITE_URL="https://academy.example", INDEXABLE=True)
    def test_indexable_routes_have_canonical_reciprocal_alternates_and_sitemap(self):
        german = reverse("de:course", kwargs={"slug": "ki-softwareentwicklung"})
        english = reverse("en:course", kwargs={"slug": "ai-software-development"})
        response = self.client.get(german)
        self.assertContains(response, f'rel="canonical" href="https://academy.example{german}"')
        self.assertContains(response, f'hreflang="en" href="https://academy.example{english}"')
        self.assertContains(response, 'type="application/ld+json"')
        self.assertNotIn("X-Robots-Tag", response.headers)
        self.assertContains(self.client.get(english), f'hreflang="de" href="https://academy.example{german}"')
        self.assertContains(self.client.get("/sitemap.xml"), f"<loc>https://academy.example{german}</loc>")
        self.assertContains(self.client.get("/sitemap.xml"), reverse("de:careers"))
        self.assertContains(self.client.get("/sitemap.xml"), reverse("en:careers"))
        self.assertNotContains(self.client.get("/sitemap.xml"), "checkout")
        self.assertContains(self.client.get("/robots.txt"), "Sitemap: https://academy.example/sitemap.xml")

    def test_preview_does_not_publish_sitemap(self):
        self.assertEqual(self.client.get("/sitemap.xml").status_code, 404)
        self.assertContains(self.client.get("/robots.txt"), "Disallow: /")


class BookingTests(StudioTestCase):
    def test_new_courses_can_be_requested(self):
        for key in ("creative", "office"):
            response = self.client.post(
                reverse("de:booking"),
                {
                    "name": "QA Learner",
                    "email": "qa@example.test",
                    "course": key,
                    "hours": "open",
                    "audience": "adult",
                },
            )
            self.assertRedirects(response, reverse("de:booking_received"))
            self.assertTrue(LessonRequest.objects.filter(course=key, language="de").exists())

    def test_request_for_minor_is_saved_with_course_and_plan(self):
        response = self.client.post(
            reverse("de:booking"),
            {
                "name": "QA Learner",
                "email": "qa@example.test",
                "course": "unity",
                "hours": "4",
                "audience": "teen",
                "message": "Unity prototype",
            },
            follow=True,
        )
        self.assertContains(response, "Anfrage angekommen")
        enquiry = LessonRequest.objects.get()
        self.assertEqual((enquiry.audience, enquiry.course, enquiry.hours), ("teen", "unity", "4"))

    def test_booking_requires_csrf(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(reverse("de:booking"), {"course": "unity"}).status_code, 403)
        self.assertFalse(LessonRequest.objects.exists())

    def test_booking_rejects_unrecognized_plan_and_invalid_email(self):
        response = self.client.post(
            reverse("en:booking"),
            {
                "name": "QA Learner",
                "email": "invalid",
                "course": "unity",
                "hours": "99",
                "audience": "adult",
            },
        )
        self.assertContains(response, "Please check the information")
        self.assertFalse(LessonRequest.objects.exists())


class LoginTests(StudioTestCase):
    def test_teacher_and_student_roles_are_checked_on_the_server(self):
        role = Group.objects.create(name="student")
        user = User.objects.create_user(username="test-student", password="test-password-Long1")
        user.groups.add(role)
        credentials = {"username": user.username, "password": "test-password-Long1"}
        response = self.client.post(reverse("en:teacher_login"), credentials)
        self.assertContains(response, "Please enter a correct username and password")
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertRedirects(
            self.client.post(reverse("en:student_login"), credentials), reverse("en:account")
        )
        self.assertEqual(self.client.get(reverse("en:logout")).status_code, 405)
        self.assertRedirects(self.client.post(reverse("en:logout")), reverse("en:home"))
        self.assertNotIn("_auth_user_id", self.client.session)


class ContractNoticeTests(StudioTestCase):
    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_withdrawal_receipt_is_downloadable_only_in_same_session(self):
        response = self.client.post(
            reverse("de:withdraw"),
            {
                "name": "QA Learner",
                "email": "qa@example.test",
                "contract": "TEST-2026",
            },
        )
        self.assertRedirects(response, reverse("de:notice_received"))
        item = ContractNotice.objects.get()
        self.assertEqual(item.kind, "withdraw")
        self.assertIsNotNone(item.confirmation_sent_at)
        self.assertIn("TEST-2026", mail.outbox[0].body)
        download = self.client.get(reverse("de:notice_download"))
        self.assertIn("attachment", download.headers["Content-Disposition"])
        self.assertContains(download, str(item.reference))
        self.assertEqual(Client().get(reverse("de:notice_download")).status_code, 404)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    @patch("studio.notices.send_mail", side_effect=OSError("SMTP unavailable"))
    def test_cancellation_survives_email_failure(self, _send_mail):
        response = self.client.post(
            reverse("en:cancel"),
            {
                "name": "QA Learner",
                "email": "qa@example.test",
                "contract": "TEST-2026",
                "termination_type": "extraordinary",
                "reason": "Test notice",
                "requested_end": "2026-12-30",
            },
            follow=True,
        )
        self.assertContains(response, "Download your receipt")
        item = ContractNotice.objects.get()
        self.assertIsNone(item.confirmation_sent_at)
        self.assertContains(self.client.get(reverse("en:notice_download")), "Test notice")


class CheckoutTests(StudioTestCase):
    def test_checkout_is_off_without_config(self):
        response = self.client.post(
            reverse("de:checkout"), {"hours": "4", "adult": "yes", "provider": "stripe"}
        )
        self.assertContains(response, "Checkout nicht verfügbar")
        self.assertNotIn("Location", response.headers)
        self.assertEqual(self.client.get(reverse("de:checkout")).status_code, 405)

    @override_settings(
        CHECKOUT_SANDBOX=True,
        STRIPE_SECRET_KEY="sk_test_fixture",
        STRIPE_PRICES={4: "price_fixture"},
        PLAN_PRICES={4: "4000"},
    )
    @patch(
        "studio.payments.stripe_checkout", return_value="https://checkout.stripe.com/c/pay/cs_test_fixture"
    )
    def test_sandbox_client_handoff_requires_adult_confirmation(self, provider):
        url = reverse("en:checkout")
        args = {"hours": "4", "provider": "stripe"}
        self.client.post(url, args)
        provider.assert_not_called()
        response = self.client.post(url, {**args, "adult": "yes"})
        self.assertEqual(response.headers["Location"], "https://checkout.stripe.com/c/pay/cs_test_fixture")

    @override_settings(
        CHECKOUT_SANDBOX=True,
        STRIPE_SECRET_KEY="sk_test_fixture",
        STRIPE_PRICES={4: "price_fixture"},
        PLAN_PRICES={4: "4000"},
    )
    @patch("studio.payments.stripe_checkout", return_value="https://example.test/")
    def test_provider_response_must_match_expected_host(self, _provider):
        request = self.client.get("/").wsgi_request
        with self.assertRaises(CheckoutUnavailable):
            start_checkout(request, "stripe", 4, "de")
