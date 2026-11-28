from django.db import models
from django.db.models import Q

class Apprenant(models.Model):

    nom = models.CharField(max_length = 50, null=False, blank=False)
    postnom = models.CharField(max_length = 50, null=False, blank=False)
    prenom = models.CharField(max_length = 50, null=False, blank=False)
    email = models.EmailField(null=True, blank=False, unique=True)
    SEXE = [
        ("M", "Masculin"),
        ("F", "Feminin"),
    ]
    sexe = models.CharField(max_length=1, choices=SEXE, null=False, default='M')
    photo = models.ImageField(upload_to='photos/', null=True, blank=True, help_text="La photo doit etre d'au moins de 5MB")
    date = models.DateField(auto_now_add=True)

    formations = models.ManyToManyField('Formation', through='Inscription', related_name='apprenants')

    class Meta :
        ordering = [
            "date",
        ]

    @property
    def est_inscrit(self):
        return self.inscriptions.filter(is_deleted=False).exists()


    def __str__(self):
        return f"{self.nom} {self.postnom} {self.prenom}"

class Formation(models.Model):

    titre = models.CharField(max_length = 100, unique=True, null=False, blank=False)
    description = models.TextField(null=True, blank=True)
    date_debut = models.DateField(null=False, blank=False)
    date_fin = models.DateField(null=False, blank=False)


    def __str__(self):
        return self.titre

class Inscription(models.Model):

    apprenant = models.ForeignKey(Apprenant, on_delete=models.CASCADE, related_name='inscriptions')
    formation = models.ForeignKey(Formation, on_delete=models.CASCADE, related_name='inscriptions')
    date_inscription = models.DateField(auto_now_add=True)
    payement_effectue = models.BooleanField(default=False)
    is_deleted = models.BooleanField(default=False)
    date_suppression = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'inscription'
        verbose_name_plural = 'inscriptions'
        constraints = [
            models.UniqueConstraint(
                fields=('apprenant', 'formation'),
                condition=Q(is_deleted=False),
                name='unique_active_apprenant_formation',
            ),
        ]


    def __str__(self):
        return f"{self.apprenant} - {self.formation}"
