from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .content import COURSES


class LocalizedForm(forms.Form):
    def __init__(self, *args, lang, **kwargs):
        super().__init__(*args, **kwargs)
        self.lang = lang

    def label(self, field, de, en):
        self.fields[field].label = de if self.lang == "de" else en


class LessonForm(LocalizedForm):
    name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={"autocomplete": "name"}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={"autocomplete": "email"}))
    course = forms.ChoiceField()
    hours = forms.ChoiceField()
    audience = forms.ChoiceField()
    message = forms.CharField(max_length=1500, required=False, widget=forms.Textarea(attrs={"rows": 4}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        german = self.lang == "de"
        self.label("name", "Name", "Name")
        self.label("email", "E-Mail", "Email")
        self.label("course", "Was interessiert dich?", "What would you like to learn?")
        self.label("hours", "Stundenmodell", "Lesson plan")
        self.label("audience", "Wer nimmt teil?", "Who is taking the lesson?")
        self.label(
            "message", "Was möchtest du ausprobieren? (optional)", "What would you like to try? (optional)"
        )
        self.fields["course"].choices = [
            ("open", "Noch offen" if german else "Still deciding"),
            *((key, course[self.lang][0]) for key, course in COURSES.items()),
        ]
        self.fields["course"].help_text = COURSES["office"]["notice"][self.lang]
        self.fields["hours"].choices = [
            ("open", "Erste Stunde" if german else "First lesson"),
            *((str(n), f"{n} Stunden im Monat" if german else f"{n} hours per month") for n in (4, 8, 12)),
            ("extra", "Zusatzstunden zum Abo" if german else "Extra hours on an active plan"),
        ]
        self.fields["audience"].choices = (
            ("", "Bitte auswählen" if german else "Please choose"),
            ("adult", "18 oder älter" if german else "18 or older"),
            ("teen", "16 oder 17" if german else "16 or 17"),
            ("guardian", "Ich bin erziehungsberechtigt" if german else "I’m a parent or legal guardian"),
        )


class NoticeForm(LocalizedForm):
    name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={"autocomplete": "name"}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={"autocomplete": "email"}))
    contract = forms.CharField(max_length=120)
    termination_type = forms.ChoiceField()
    reason = forms.CharField(max_length=1000, required=False, widget=forms.Textarea(attrs={"rows": 3}))
    requested_end = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))

    def __init__(self, *args, kind, **kwargs):
        super().__init__(*args, **kwargs)
        german = self.lang == "de"
        self.kind = kind
        self.label("name", "Vor- und Nachname", "Full name")
        self.label("email", "E-Mail für die Bestätigung", "Email for confirmation")
        self.label(
            "contract", "Vertragsnummer oder Beschreibung des Vertrags", "Contract number or description"
        )
        if kind == "withdraw":
            for field in ("termination_type", "reason", "requested_end"):
                del self.fields[field]
            return
        self.label("termination_type", "Art der Kündigung", "Type of cancellation")
        self.label(
            "reason",
            "Grund bei außerordentlicher Kündigung (optional)",
            "Reason for early cancellation (optional)",
        )
        self.label("requested_end", "Gewünschtes Vertragsende (optional)", "Requested end date (optional)")
        self.fields["termination_type"].choices = (
            ("ordinary", "Ordentlich" if german else "Ordinary"),
            ("extraordinary", "Außerordentlich" if german else "Extraordinary"),
        )

    def clean(self):
        data = super().clean()
        if data.get("termination_type") == "ordinary":
            data["reason"] = ""
        return data


class RoleLoginForm(AuthenticationForm):
    def __init__(self, *args, role, lang, **kwargs):
        self.role = role
        self.lang = lang
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Benutzername" if lang == "de" else "Username"
        self.fields["username"].widget.attrs["autocomplete"] = "username"
        self.fields["password"].label = "Passwort" if lang == "de" else "Password"

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.groups.filter(name=self.role).exists():
            raise self.get_invalid_login_error()
