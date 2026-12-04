from django.contrib import admin
from freelance.models import ProjectRequestDb,ProjectDb,ProjectMembersDb,TaskDb
# Register your models here.
admin.site.register([ProjectRequestDb, ProjectDb, ProjectMembersDb, TaskDb])
