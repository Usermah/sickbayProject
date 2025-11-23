from django import forms
from django.contrib.auth import authenticate

class LoginForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={'class':'rounded-md border px-3 py-2'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class':'rounded-md border px-3 py-2'}))

    def clean(self):
        cleaned = super().clean()
        u = cleaned.get("username")
        p = cleaned.get("password")
        if u and p:
            user = authenticate(username=u, password=p)
            if not user:
                raise forms.ValidationError("Invalid credentials")
            cleaned['user'] = user
        return cleaned

class AdmitForm(forms.Form):
    name = forms.CharField(max_length=200)
    age = forms.IntegerField(required=False)
    gender = forms.ChoiceField(choices=[("male","Male"),("female","Female"),("other","Other")])
    ward = forms.ChoiceField(choices=[("male","Male Ward"),("female","Female Ward"),("icu","ICU"),("pediatrics","Pediatrics")])
    diagnosis = forms.CharField(required=False)
