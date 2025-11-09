from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .models import Todo, TodoCategory
from .forms import TodoForm, TodoCategoryForm, TodoFilterForm
import datetime

def todo_list(request):
    todos = Todo.objects.all()
    filter_form = TodoFilterForm(request.GET)
    
    # Apply filters
    if filter_form.is_valid():
        status = filter_form.cleaned_data.get('status')
        category = filter_form.cleaned_data.get('category')
        priority = filter_form.cleaned_data.get('priority')
        search = filter_form.cleaned_data.get('search')
        
        if status == 'completed':
            todos = todos.filter(completed=True)
        elif status == 'active':
            todos = todos.filter(completed=False)
        elif status == 'overdue':
            todos = todos.filter(completed=False, due_date__lt=datetime.date.today())
            
        if category:
            todos = todos.filter(category=category)
            
        if priority:
            todos = todos.filter(priority=priority)
            
        if search:
            todos = todos.filter(Q(title__icontains=search) | Q(description__icontains=search))
    
    # Pagination
    paginator = Paginator(todos, 6)  # Show 6 todos per page
    page = request.GET.get('page')
    try:
        todos = paginator.page(page)
    except PageNotAnInteger:
        todos = paginator.page(1)
    except EmptyPage:
        todos = paginator.page(paginator.num_pages)
    
    # Stats for dashboard
    stats = {
        'total': Todo.objects.count(),
        'completed': Todo.objects.filter(completed=True).count(),
        'active': Todo.objects.filter(completed=False).count(),
        'overdue': Todo.objects.filter(completed=False, due_date__lt=datetime.date.today()).count(),
    }
    
    categories = TodoCategory.objects.all()
    
    return render(request, 'todo_app/todo_list.html', {
        'todos': todos, 
        'filter_form': filter_form,
        'stats': stats,
        'categories': categories
    })

def todo_detail(request, pk):
    todo = get_object_or_404(Todo, pk=pk)
    return render(request, 'todo_app/todo_detail.html', {'todo': todo})

def todo_create(request):
    if request.method == 'POST':
        form = TodoForm(request.POST)
        if form.is_valid():
            todo = form.save()
            messages.success(request, 'Todo created successfully!')
            return redirect('todo_list')
    else:
        form = TodoForm()
    return render(request, 'todo_app/todo_form.html', {'form': form, 'action': 'Create'})

def todo_update(request, pk):
    todo = get_object_or_404(Todo, pk=pk)
    if request.method == 'POST':
        form = TodoForm(request.POST, instance=todo)
        if form.is_valid():
            form.save()
            messages.success(request, 'Todo updated successfully!')
            return redirect('todo_list')
    else:
        form = TodoForm(instance=todo)
    return render(request, 'todo_app/todo_form.html', {'form': form, 'todo': todo, 'action': 'Update'})

def todo_delete(request, pk):
    todo = get_object_or_404(Todo, pk=pk)
    if request.method == 'POST':
        todo.delete()
        messages.success(request, 'Todo deleted successfully!')
        return redirect('todo_list')
    return render(request, 'todo_app/todo_confirm_delete.html', {'todo': todo})

def category_list(request):
    categories = TodoCategory.objects.all()
    return render(request, 'todo_app/category_list.html', {'categories': categories})

def category_create(request):
    if request.method == 'POST':
        form = TodoCategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category created successfully!')
            return redirect('category_list')
    else:
        form = TodoCategoryForm()
    return render(request, 'todo_app/category_form.html', {'form': form, 'action': 'Create'})

def category_update(request, pk):
    category = get_object_or_404(TodoCategory, pk=pk)
    if request.method == 'POST':
        form = TodoCategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category updated successfully!')
            return redirect('category_list')
    else:
        form = TodoCategoryForm(instance=category)
    return render(request, 'todo_app/category_form.html', {'form': form, 'category': category, 'action': 'Update'})

def category_delete(request, pk):
    category = get_object_or_404(TodoCategory, pk=pk)
    if request.method == 'POST':
        category.delete()
        messages.success(request, 'Category deleted successfully!')
        return redirect('category_list')
    return render(request, 'todo_app/category_confirm_delete.html', {'category': category})

# API endpoints for AJAX calls
def api_todo_toggle(request, pk):
    if request.method == 'POST':
        todo = get_object_or_404(Todo, pk=pk)
        todo.completed = not todo.completed
        todo.save()
        return JsonResponse({
            'status': 'success', 
            'completed': todo.completed,
            'stats': {
                'total': Todo.objects.count(),
                'completed': Todo.objects.filter(completed=True).count(),
                'active': Todo.objects.filter(completed=False).count(),
                'overdue': Todo.objects.filter(completed=False, due_date__lt=datetime.date.today()).count(),
            }
        })
    return JsonResponse({'status': 'error'}, status=400)