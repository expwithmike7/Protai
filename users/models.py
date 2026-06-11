from django.db import models

class Userprofile(models.Model):
    username = models.CharField (max_length=50)
    email = models.EmailField()
    resume = models.FileField(upload_to = 'resumes/')
    
    def __str__(self):
        return self.username# Create your models here.
