from django.db import models

class Task(models.Model):
    
    title = models.CharField( max_length=155, null=True, blank=True, default=None)
    description =  models.TextField(null=True, blank=True)
    due_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "tasks"
    
    def __str__(self) -> str:
        return super().__str__()


    