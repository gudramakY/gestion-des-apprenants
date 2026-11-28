from django import forms
from .models import Apprenant, Formation, Inscription

class ApprenantForm(forms.ModelForm):
    class Meta:
        model = Apprenant
        fields = [
            'nom',
            'postnom',
            'prenom',
            'email',
            'sexe',
            'photo',
        ]
        widgets = {
            "photo":forms.ClearableFileInput(attrs={
                "class":"input-photo",
                "accept": "image/"
            }),
            "nom": forms.TextInput(attrs={
                'class':'input-form'
            }),
            "postnom": forms.TextInput(attrs={
                'class':'input-form'
            }),
            "prenom": forms.TextInput(attrs={
                'class':'input-form'
            }),
            "email": forms.TextInput(attrs={
                'class':'input-form'
            }),
            "sexe": forms.RadioSelect(attrs={
                'class':'input-sexe'
            })
        }

class FormationForm(forms.ModelForm):
    class Meta:
        model = Formation
        fields = [
            "titre",
            "description",
            'date_debut',
            'date_fin',
        ]
        widgets = {
            "titre":forms.TextInput(attrs={
                'class':'input-form'
            }),
            "description":forms.Textarea(attrs={
                'class':'input-form',
                'rows': 4,
            }),
            "date_debut": forms.DateInput(attrs={
                'class':'input-form',
                'type':'date'
            }),
            "date_fin": forms.DateInput(attrs={
                'class':'input-form',
                'type':'date'
            })
        }

class InscriptionForm(forms.ModelForm):
    class Meta:
        model = Inscription
        fields = [
            "apprenant",
            "formation",
            "payement_effectue",
        ]
        widgets = {
            "apprenant":forms.Select(attrs={
                'class':'all'
            }),
            "formation":forms.Select(attrs={
                'class':'all'
            }),
            "payement_effectue":forms.CheckboxInput(attrs={
                'class':'check'
            })
        }

    def clean(self):
        cleaned_data = super().clean()
        apprenant = cleaned_data.get('apprenant')
        formation = cleaned_data.get('formation')
        if apprenant and formation:
            active = Inscription.objects.filter(
                apprenant=apprenant,
                formation=formation,
                is_deleted=False,
            )
            if self.instance.pk:
                active = active.exclude(pk=self.instance.pk)
            if active.exists():
                raise forms.ValidationError(
                    "Cet apprenant est deja inscrit a cette formation."
                )
        return cleaned_data

    def validate_unique(self):
        pass