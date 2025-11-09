from django import forms
from .models import Todo, TodoCategory
from datetime import date

class TodoForm(forms.ModelForm):
    class Meta:
        model = Todo
        fields = ['title', 'description', 'completed', 'due_date', 'priority', 'category']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter task title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Enter task description'}),
            'completed': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
        }
        
    def clean_due_date(self):
        due_date = self.cleaned_data.get('due_date')
        if due_date and due_date < date.today():
            raise forms.ValidationError("Due date cannot be in the past!")
        return due_date

class TodoCategoryForm(forms.ModelForm):
    class Meta:
        model = TodoCategory
        fields = ['name', 'color']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Category Name'}),
            'color': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
        }

class TodoFilterForm(forms.Form):
    STATUS_CHOICES = (
        ('', 'All Status'),
        ('completed', 'Completed'),
        ('active', 'Active'),
        ('overdue', 'Overdue'),
    )
    
    status = forms.ChoiceField(choices=STATUS_CHOICES, required=False, widget=forms.Select(attrs={'class': 'form-select'}))
    category = forms.ModelChoiceField(queryset=TodoCategory.objects.all(), required=False, empty_label="All Categories", widget=forms.Select(attrs={'class': 'form-select'}))
    priority = forms.ChoiceField(choices=(('', 'All Priorities'),) + Todo.PRIORITY_CHOICES, required=False, widget=forms.Select(attrs={'class': 'form-select'}))
    search = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Search todos...'}))