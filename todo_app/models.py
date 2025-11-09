from django.db import models
from django.urls import reverse
from django.utils import timezone
import datetime

class TodoCategory(models.Model):
    name = models.CharField(max_length=100)
    color = models.CharField(max_length=20, default="#3498db")
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "Categories"

class Todo(models.Model):
    PRIORITY_CHOICES = (
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    )
    
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    due_date = models.DateField(null=True, blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    category = models.ForeignKey(TodoCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='todos')

    def __str__(self):
        return self.title
        
    def get_absolute_url(self):
        return reverse('todo_detail', args=[str(self.id)])
        
    def is_overdue(self):
        if self.due_date and not self.completed:
            return self.due_date < datetime.date.today()
        return False
        
    class Meta:
        ordering = ['-created_at']