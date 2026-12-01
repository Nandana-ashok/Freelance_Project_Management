from django.db import models
from django.contrib.auth.models import User


# Create your models here.
class ProjectRequestDb(models.Model):

   client = models.ForeignKey(User,on_delete=models.CASCADE,related_name='project_requests')
   project_manager = models.ForeignKey(User,on_delete=models.SET_NULL,null=True,blank=True,related_name='managed_project_requests')

   title = models.CharField(max_length=100)
   description = models.TextField()
   requirements = models.TextField(blank=True)
   budget = models.DecimalField(max_digits=8,decimal_places=2)
   expected_start_date = models.DateField()
   expected_end_date = models.DateField()
   technologies_required = models.CharField(max_length=200,blank=True)
   reference_url = models.URLField(blank=True)
   
   STATUS_CHOICES = [
      ('pending','Pending'),
      ('accepted','Accepted'),
      ('rejected','Rejected'),
      ('cancelled','Cancelled')
   ]
   status = models.CharField(max_length=20,choices=STATUS_CHOICES,default='pending')
   created_at = models.DateTimeField(auto_now_add=True)

   def __str__(self):
    return f"{self.title} - {self.client.username}"



class ProjectDb(models.Model):
   
   client = models.ForeignKey(User,on_delete=models.CASCADE,related_name='client_projects')
   project_manager = models.ForeignKey(User,on_delete=models.CASCADE,related_name='managed_projects')
   project_request = models.OneToOneField(ProjectRequestDb,on_delete=models.PROTECT,
                                          related_name="request_project",null=True,blank=True)
   title = models.CharField(max_length=100)
   description = models.TextField()
   requirements = models.TextField(blank=True)
   budget = models.DecimalField(max_digits=8,decimal_places=2)
   start_date = models.DateField()
   end_date = models.DateField()
   STATUS_CHOICES = (
      ('planned','Planned'),
      ('in_progress','In_Progress'),
      ('completed','Completed'),
      ('canceled','Canceled')
   )
   status = models.CharField(max_length=30,choices=STATUS_CHOICES,default='planned')
   created_at = models.DateTimeField(auto_now_add=True)
   updated_at = models.DateTimeField(auto_now= True)

   def __str__(self):
      return self.title

class ProjectMembersDb(models.Model):

   user = models.ForeignKey(User,on_delete=models.CASCADE,related_name="membership")
   project = models.ForeignKey(ProjectDb,on_delete=models.CASCADE,related_name="members")
   created_at = models.DateTimeField(auto_now_add=True)

   class Meta:
      constraints = [models.UniqueConstraint(fields=['user','project'],name='uniques_project_member')]

   def __str__(self):
      return f"{self.user.username} - {self.project.title}"

    
class TaskDb(models.Model):

   project = models.ForeignKey(ProjectDb,on_delete=models.CASCADE,related_name='project_related_task')
   assigned_to = models.ForeignKey(User,on_delete=models.SET_NULL,related_name='task_assigned',null=True,blank=True)

   title = models.CharField(max_length=100)
   description = models.TextField()
   due_date = models.DateField()

   STATUS_CHOICES = [
      ('pending','Pending'),
      ('in_progress','In_progress'),
      ('completed','Completed')
   ]

   status = models.CharField(max_length=20,choices=STATUS_CHOICES,default='pending')
   created_at = models.DateTimeField(auto_now_add=True)
   updated_at = models.DateTimeField(auto_now=True)

   def __str__(self):
      return self.title

