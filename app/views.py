from django.shortcuts import render, redirect, get_object_or_404
from app.forms import AlunosForm
from app.models import Alunos
from django.core.paginator import Paginator

# Create your views here.

def home(request):
    data = {}
    search = request.GET.get('search')
    if search:
        alunos = Alunos.objects.filter(nome__icontains=search).order_by('id')
    else:
        alunos = Alunos.objects.all().order_by('id')

    paginator = Paginator(alunos, 5)  # Paginação com a quantidade de itens informados
    pages = request.GET.get('page')
    data['db'] = paginator.get_page(pages)
    return render(request, 'index.html', data)

def form(request):
    data = {}
    data['form'] = AlunosForm()
    return render(request, 'form.html', data)

def create(request):
    form = AlunosForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('home')
    return render(request, 'form.html', {'form': form})

def view(request, pk):
    data = {}
    data['db'] = get_object_or_404(Alunos, pk=pk)
    return render(request, 'view.html', data)

def edit(request, pk):
    data = {}
    data['db'] = get_object_or_404(Alunos, pk=pk)
    data['form'] = AlunosForm(instance=data['db'])
    return render(request, 'form.html', data)

def update(request, pk):
    data = {}
    data['db'] = get_object_or_404(Alunos, pk=pk)
    form = AlunosForm(request.POST or None, instance=data['db'])
    if form.is_valid():
        form.save()
        return redirect('home')
    return render(request, 'form.html', {'form': form, 'db': data['db']})

def delete(request, pk):
    db = get_object_or_404(Alunos, pk=pk)
    db.delete()
    return redirect('home')
