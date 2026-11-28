from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Apprenant, Formation, Inscription
from django.http import HttpResponse
from django.contrib import messages
from django.template import loader
from .forms import ApprenantForm, FormationForm,InscriptionForm
from django.db.models import Count, Q
from django.utils import timezone


@login_required
def accueil(request):
    inscriptions_actives = Inscription.objects.filter(is_deleted=False)
    context = {
        'apprenants_inscrits': Apprenant.objects.filter(
            inscriptions__is_deleted=False
        ).distinct().count(),
        'nombre_inscriptions': inscriptions_actives.count(),
        'nombre_formations': Formation.objects.count(),
        'nombre_inscriptions_supprimees': Inscription.objects.filter(
            is_deleted=True
        ).count(),
        'inscriptions_recentes': inscriptions_actives.select_related(
            'apprenant', 'formation'
        ).order_by('-date_inscription', '-id')[:6],
        'titre':'Accueil',
    }
    return render(request, 'gestion/accueil.html', context)


@login_required
def get_apprenant(request):
    apprenant = Apprenant.objects.all()
    q = request.GET.get('q', '')
    statut = request.GET.get('statut', 'tous')
    if q :
        apprenant = apprenant.filter(
            Q(nom__icontains = q)|
            Q(prenom__icontains = q)|
            Q(postnom__icontains=q)
        )

    if statut == 'inscrit':
        apprenant = apprenant.filter(inscriptions__is_deleted=False).distinct()
    elif statut == 'non_inscrit':
        apprenant = Apprenant.objects.filter(
            ~Q(inscriptions__is_deleted=False)
        ).distinct()
    context = {
        'apprenant':apprenant,
        'statut':statut,
        'q':q,
        'titre':'Accueil'
    }
    return render(request, 'gestion/app.html', context)

@login_required
def get_formation(request):
    formations = Formation.objects.annotate(
        nombre_inscrits=Count(
            'inscriptions',
            filter=Q(inscriptions__is_deleted=False),
        )
    ).order_by('date_debut')
    return render(request, 'gestion/forma.html', {
        'formations': formations,
        'today': timezone.localdate(),
    })


@login_required
def detail_formation(request, id):
    formation = get_object_or_404(Formation, id=id)
    inscriptions = formation.inscriptions.filter(
        is_deleted=False
    ).select_related('apprenant').order_by(
        'apprenant__nom', 'apprenant__prenom'
    )
    return render(request, 'gestion/participants.html', {
        'formation': formation,
        'inscriptions': inscriptions,
    })


# supression d'une inscription
@login_required
def delete_inscription(request, id):
    inscription = get_object_or_404(Inscription, id = id)
    if request.method == 'POST':
        inscription.is_deleted = True
        inscription.date_suppression = timezone.now()
        inscription.save(update_fields=['is_deleted', 'date_suppression'])
        return redirect("gestion:app")
    return render(request, 'gestion/confirme.html', {'inscription':inscription})


@login_required
def inscriptions_supprimees(request):
    inscriptions = Inscription.objects.filter(is_deleted=True).select_related(
        'apprenant', 'formation'
    )
    return render(request, 'gestion/inscriptions_supprimees.html', {
        'inscriptions': inscriptions,
    })


@login_required
def restore_inscription(request, id):
    inscription = get_object_or_404(Inscription, id=id, is_deleted=True)
    if request.method == 'POST':
        active_exists = Inscription.objects.filter(
            apprenant=inscription.apprenant,
            formation=inscription.formation,
            is_deleted=False,
        ).exists()
        if active_exists:
            messages.error(request, "Cette inscription est deja active.")
        else:
            inscription.is_deleted = False
            inscription.date_suppression = None
            inscription.save(update_fields=['is_deleted', 'date_suppression'])
            messages.success(request, "Inscription restauree avec succes.")
        return redirect('gestion:inscriptions_supprimees')
    return redirect('gestion:inscriptions_supprimees')

# Suppression d'un apprenant
@login_required
def delete_app(request, id):
    apprenant = get_object_or_404(Apprenant, id = id)
    template = loader.get_template("gestion/confirme-app.html")
    if request.method == 'POST':
        if apprenant.photo:
            apprenant.photo.delete(save=False)
        apprenant.delete()
        return redirect("gestion:list")
    context = {'apprenant': apprenant}
    return HttpResponse(template.render(context, request))

# Suppression d'une formation
@login_required
def delete_forma(request, id):
    formation = get_object_or_404(Formation, id = id)
    template = loader.get_template("gestion/forma.html")
    if request.method == 'POST':
        formation.delete()
        return redirect("gestion:forma")
    context = {'formation':formation}
    return HttpResponse(template.render(context, request))


# Update apprenant 
@login_required
def update_app(request,id):
    apprenant = get_object_or_404(Apprenant, id = id)
    template = loader.get_template("gestion/add_app.html")
    if request.method == 'POST':
        apprenant_form = ApprenantForm(request.POST, request.FILES, instance=apprenant)
        if apprenant_form.is_valid():
            apprenant_form.save()
            return redirect("gestion:list")
    else:
        apprenant_form = ApprenantForm(instance=apprenant)
    context = {'apprenant':apprenant_form, 'titre':"Modification d'un apprenant"}
    return HttpResponse(template.render(context, request))

# Update Formation
@login_required
def update_forma(request, id):
    formation = get_object_or_404(Formation, id = id)
    template = loader.get_template("gestion/add_forma.html")
    if request.method == 'POST':
        form = FormationForm(request.POST, instance=formation)
        if form.is_valid():
            form.save()
            return redirect("gestion:forma")
    else:
        form = FormationForm(instance=formation)
    context = {'formation':form, 'titre':"Modifier une formation"}
    return HttpResponse(template.render(context, request))

# Update Inscription
@login_required
def update_insc(request, id):
    inscription = get_object_or_404(Inscription, id = id)
    if request.method =='POST':
        inscription_form = InscriptionForm(request.POST,instance=inscription)
        if inscription_form.is_valid():
            inscription_form.save()
            return redirect('gestion:app')
    else:
        inscription_form = InscriptionForm(instance=inscription)
    return render(request, 'gestion/add.html', {'inscription':inscription_form, 'titre':"Modifaction de l'inscription"})


@login_required
def add_apprenant(request):
    apprenant_form = ApprenantForm(request.POST, request.FILES)
    if request.method == "POST":
       if apprenant_form.is_valid():
            apprenant_form.save()
            return redirect("gestion:app")
    else:
        apprenant_form = ApprenantForm()
    return render(request, 'gestion/add_app.html', {'apprenant':apprenant_form, 'titre':"Ajout d'un apprenant"})

@login_required
def add_formation(request):
    if request.method == 'POST':
        formation_form = FormationForm(request.POST)
        if formation_form.is_valid():
            formation_form.save()
            return redirect('gestion:forma')
    else:
        formation_form = FormationForm()
    return render(request, 'gestion/add_forma.html', {'formation':formation_form, 'titre':"Ajout d'une formation"})


@login_required
def inscription(request):

    if request.method == 'POST':
        inscription_form = InscriptionForm(request.POST)
        if inscription_form.is_valid():
            apprenant = inscription_form.cleaned_data['apprenant']
            formation = inscription_form.cleaned_data['formation']
            deleted = Inscription.objects.filter(
                apprenant=apprenant,
                formation=formation,
                is_deleted=True,
            ).first()
            if deleted:
                deleted.is_deleted = False
                deleted.date_suppression = None
                deleted.payement_effectue = inscription_form.cleaned_data['payement_effectue']
                deleted.save()
            else:
                inscription_form.save()
            messages.success(request, "Votre inscription est enregistree dans notre base de donnees avec succes")
            return redirect('gestion:app')
    else:
        inscription_form = InscriptionForm()
    context = {
        'inscription':inscription_form,
        'titre':"Inscription",
    }
    return render(request, 'gestion/add.html', context)


@login_required
def succes(request):
    template = loader.get_template("gestion/succes.html")
    return HttpResponse(render(template, request))
        

@login_required
def detail(request, id):
    template = loader.get_template("gestion/detail.html")
    apprenant = get_object_or_404(Apprenant, id = id)
    inscriptions = apprenant.inscriptions.filter(is_deleted=False)
    context = {
        'apprenant':apprenant,
        'inscriptions':inscriptions,
        'titre':'detail'
    }
    return HttpResponse(template.render(context, request))


# modifier ou supprimer un apprenent
@login_required
def apprenant(request):
    apprenant = Apprenant.objects.all()
    q = request.GET.get('q', '')
    statut = request.GET.get('statut', 'tous')
    if q :
        apprenant = apprenant.filter(
            Q(nom__icontains = q)|
            Q(prenom__icontains = q)|
            Q(postnom__icontains=q)
        )

    if statut == 'inscrit':
        apprenant = apprenant.filter(inscriptions__isnull =False).distinct()
    elif statut == 'non_inscrit':
        apprenant = apprenant.filter(inscriptions__isnull = True)
    context = {
        'apprenant':apprenant,
        'statut':statut,
        'q':q,
        'titre':'Accueil'
    }
    return render(request, 'gestion/list.html', context)