from django.shortcuts import render, redirect, get_object_or_404
from .models import Apprenant, Formation, Inscription
from django.http import HttpResponse
from django.contrib import messages
from django.template import loader
from .forms import ApprenantForm, FormationForm,InscriptionForm
from django.db.models import Q


def accueil(request):
    template = loader.get_template('gestion/accueil.html')
    apprenant = Apprenant.objects.all()
    formation = Formation.objects.all()
    inscription = Inscription.objects.all()
    context = {
        'apprenant':apprenant,
        'formation':formation,
        'inscription':inscription,
        'titre':'Accueil',
    }
    return HttpResponse(template.render(context, request))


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
        apprenant = apprenant.filter(inscriptions__isnull =False).distinct()
    elif statut == 'non_inscrit':
        apprenant = apprenant.filter(inscriptions__isnull = True)
    context = {
        'apprenant':apprenant,
        'statut':statut,
        'q':q,
        'titre':'Accueil'
    }
    return render(request, 'gestion/app.html', context)

def get_formation(request):
    formation = Formation.objects.all()
    return render(request, 'gestion/forma.html', {'formation':formation})



# supression d'une inscription
def delete_inscription(request, id):
    inscription = get_object_or_404(Inscription, id = id)
    if request.method == 'POST':
        if inscription.apprenant.photo:
            inscription.apprenant.photo.delete(save=False)
        inscription.delete()
        return redirect("gestion:app")
    return render(request, 'gestion/confirme.html', {'inscription':inscription})

# Suppression d'un apprenant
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
def delete_forma(request, id):
    formation = get_object_or_404(Formation, id = id)
    template = loader.get_template("gestion/forma.html")
    if request.method == 'POST':
        formation.delete()
        return redirect("gestion:forma")
    context = {'formation':formation}
    return HttpResponse(template.render(context, request))


# Update apprenant 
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
    context = {'form':form, 'titre':"Modifaction d'une formation"}
    return HttpResponse(template.render(context, request))

# Update Inscription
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


def add_apprenant(request):
    apprenant_form = ApprenantForm(request.POST, request.FILES)
    if request.method == "POST":
       if apprenant_form.is_valid():
            apprenant_form.save()
            return redirect("gestion:app")
    else:
        apprenant_form = ApprenantForm()
    return render(request, 'gestion/add_app.html', {'apprenant':apprenant_form, 'titre':"Ajout d'un apprenant"})

def add_formation(request):
    if request.method == 'POST':
        formation_form = FormationForm(request.POST)
        if formation_form.is_valid():
            formation_form.save()
            return redirect('gestion:forma')
    else:
        formation_form = FormationForm()
    return render(request, 'gestion/add_forma.html', {'formation':formation_form, 'titre':"Ajout d'une formation"})


def inscription(request):

    if request.method == 'POST':
        inscription_form = InscriptionForm(request.POST)
        if inscription_form.is_valid():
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


def succes(request):
    template = loader.get_template("gestion/succes.html")
    return HttpResponse(render(template, request))
        

def detail(request, id):
    template = loader.get_template("gestion/detail.html")
    apprenant = get_object_or_404(Apprenant, id = id)
    inscriptions = apprenant.inscriptions.all()
    context = {
        'apprenant':apprenant,
        'inscriptions':inscriptions,
        'titre':'detail'
    }
    return HttpResponse(template.render(context, request))


# modifier ou supprimer un apprenent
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