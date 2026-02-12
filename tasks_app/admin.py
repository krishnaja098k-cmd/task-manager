from django.contrib import admin
from tasks_app.models import Project, Task  # updated import from new app folder

# Register your models here.
admin.site.register(Project)
admin.site.register(Task)
