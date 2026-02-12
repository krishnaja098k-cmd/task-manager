from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from tasks_app.models import Project, Task  # updated import
from django.db.models import Q

# ------------------------
# REGISTER
# ------------------------
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created successfully. Please login.')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'task/register.html', {'form': form})

# ------------------------
# LOGIN
# ------------------------
def login_view(request):
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        return redirect('home')  # go to dashboard/project list
    return render(request, 'task/login.html', {'form': form})

# ------------------------
# LOGOUT
# ------------------------
@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

# ------------------------
# DASHBOARD / HOME
# ------------------------
@login_required
def home(request):
    projects = Project.objects.filter(user=request.user)
    return render(request, 'task/project_list.html', {'projects': projects})

# ------------------------
# PROJECTS CRUD
# ------------------------
@login_required
def project_create(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        if not name:
            error = "Project name is required."
            return render(request, 'task/project_form.html', {'error': error})
        Project.objects.create(user=request.user, name=name, description=description)
        return redirect('home')
    return render(request, 'task/project_form.html')

@login_required
def project_list(request):
    projects = Project.objects.filter(user=request.user)
    return render(request, 'task/project_list.html', {'projects': projects})

@login_required
def project_edit(request, pk):
    project = get_object_or_404(Project, pk=pk, user=request.user)
    if request.method == 'POST':
        project.name = request.POST.get('name')
        project.description = request.POST.get('description')
        project.save()
        return redirect('home')
    return render(request, 'task/project_edit.html', {'project': project})

@login_required
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk, user=request.user)
    if request.method == 'POST':
        project.delete()
        return redirect('home')
    return render(request, 'task/project_delete.html', {'project': project})

# ------------------------
# TASKS CRUD
# ------------------------
@login_required
def task_list(request, project_id):
    project = get_object_or_404(Project, id=project_id, user=request.user)
    tasks = Task.objects.filter(project=project)

    # Filter by status
    status = request.GET.get('status')
    if status:
        tasks = tasks.filter(status=status)

    # Search by title
    search = request.GET.get('search')
    if search:
        tasks = tasks.filter(title__icontains=search)

    # Sort by due date or created date
    sort = request.GET.get('sort')
    if sort == 'due_date':
        tasks = tasks.order_by('due_date')
    elif sort == 'created_at':
        tasks = tasks.order_by('-created_at')

    return render(request, 'task/task_list.html', {
        'project': project,
        'tasks': tasks,
        'status': status,
        'search': search,
        'sort': sort,
    })

@login_required
def task_create(request, project_id):
    project = get_object_or_404(Project, id=project_id, user=request.user)
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        status = request.POST.get('status')
        priority = request.POST.get('priority') or None
        due_date = request.POST.get('due_date') or None

        if not title or not status:
            error = "Title and Status are required."
            return render(request, 'task/task_form.html', {'project': project, 'error': error})

        Task.objects.create(
            project=project,
            title=title,
            description=description,
            status=status,
            priority=priority,
            due_date=due_date
        )
        return redirect('task_list', project_id=project.id)

    return render(request, 'task/task_form.html', {'project': project})

@login_required
def task_edit(request, project_id, task_id):
    project = get_object_or_404(Project, id=project_id, user=request.user)
    task = get_object_or_404(Task, id=task_id, project=project)
    if request.method == 'POST':
        task.title = request.POST.get('title')
        task.description = request.POST.get('description')
        task.status = request.POST.get('status')
        task.priority = request.POST.get('priority') or None
        task.due_date = request.POST.get('due_date') or None
        task.save()
        return redirect('task_list', project_id=project.id)
    return render(request, 'task/task_edit.html', {'project': project, 'task': task})

@login_required
def task_delete(request, project_id, task_id):
    project = get_object_or_404(Project, id=project_id, user=request.user)
    task = get_object_or_404(Task, id=task_id, project=project)
    if request.method == 'POST':
        task.delete()
        return redirect('task_list', project_id=project.id)
    return render(request, 'task/task_delete.html', {'project': project, 'task': task})

# ------------------------
# TASK BOARD
# ------------------------
@login_required
def task_board(request, project_id):
    project = get_object_or_404(Project, id=project_id, user=request.user)
    tasks = Task.objects.filter(project=project)

    # Separate tasks by status
    todo_tasks = tasks.filter(status='todo')
    in_progress_tasks = tasks.filter(status='in_progress')
    done_tasks = tasks.filter(status='done')

    return render(request, 'task/task_board.html', {
        'project': project,
        'todo_tasks': todo_tasks,
        'in_progress_tasks': in_progress_tasks,
        'done_tasks': done_tasks,
    })

# ------------------------
# UPDATE TASK STATUS
# ------------------------
@login_required
def task_update_status(request, project_id, task_id):
    project = get_object_or_404(Project, id=project_id, user=request.user)
    task = get_object_or_404(Task, id=task_id, project=project)

    if request.method == "POST":
        new_status = request.POST.get('status')
        if new_status in ['todo', 'in_progress', 'done']:
            task.status = new_status
            task.save()
    return redirect('task_board', project_id=project.id)
