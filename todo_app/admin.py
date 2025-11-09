from django.contrib import admin
from .models import Todo, TodoCategory

@admin.register(TodoCategory)
class TodoCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'color', 'get_todos_count')
    search_fields = ('name',)
    
    def get_todos_count(self, obj):
        return obj.todos.count()
    get_todos_count.short_description = 'Tasks Count'

@admin.register(Todo)
class TodoAdmin(admin.ModelAdmin):
    list_display = ('title', 'completed', 'priority', 'category', 'due_date', 'is_overdue', 'created_at')
    list_filter = ('completed', 'priority', 'category', 'created_at')
    search_fields = ('title', 'description')
    list_editable = ('completed', 'priority', 'category', 'due_date')
    date_hierarchy = 'created_at'
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'completed')
        }),
        ('Classification', {
            'fields': ('priority', 'category')
        }),
        ('Timing', {
            'fields': ('due_date',)
        }),
    )
    
    def is_overdue(self, obj):
        return obj.is_overdue()
    is_overdue.boolean = True
    is_overdue.short_description = 'Overdue'