from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
import datetime
from .models import Todo, TodoCategory
from .forms import TodoForm, TodoCategoryForm, TodoFilterForm

class TodoModelTest(TestCase):
    def setUp(self):
        self.category = TodoCategory.objects.create(
            name="Work",
            color="#ff5733"
        )
        self.todo = Todo.objects.create(
            title="Test Todo",
            description="Test Description",
            completed=False,
            due_date=timezone.now().date() + datetime.timedelta(days=1),
            priority="high",
            category=self.category
        )
        
    def test_todo_creation(self):
        self.assertEqual(self.todo.title, "Test Todo")
        self.assertEqual(self.todo.description, "Test Description")
        self.assertFalse(self.todo.completed)
        self.assertEqual(self.todo.priority, "high")
        self.assertEqual(self.todo.category, self.category)
    
    def test_todo_str_method(self):
        self.assertEqual(str(self.todo), "Test Todo")
        
    def test_is_overdue(self):
        # Current todo is not overdue
        self.assertFalse(self.todo.is_overdue())
        
        # Create an overdue todo
        overdue_todo = Todo.objects.create(
            title="Overdue Todo",
            due_date=timezone.now().date() - datetime.timedelta(days=1),
            completed=False
        )
        self.assertTrue(overdue_todo.is_overdue())
        
        # Completed todos are not considered overdue
        overdue_todo.completed = True
        overdue_todo.save()
        self.assertFalse(overdue_todo.is_overdue())

class CategoryModelTest(TestCase):
    def setUp(self):
        self.category = TodoCategory.objects.create(
            name="Home",
            color="#3498db"
        )
        
    def test_category_creation(self):
        self.assertEqual(self.category.name, "Home")
        self.assertEqual(self.category.color, "#3498db")
        
    def test_category_str_method(self):
        self.assertEqual(str(self.category), "Home")

class TodoFormTest(TestCase):
    def setUp(self):
        self.category = TodoCategory.objects.create(name="Test Category")
        
    def test_valid_form(self):
        today = timezone.now().date()
        tomorrow = today + datetime.timedelta(days=1)
        form_data = {
            'title': 'Test Todo',
            'description': 'Test Description',
            'due_date': tomorrow,
            'priority': 'medium',
            'category': self.category.id,
            'completed': False
        }
        form = TodoForm(data=form_data)
        self.assertTrue(form.is_valid())
        
    def test_invalid_form_past_due_date(self):
        yesterday = timezone.now().date() - datetime.timedelta(days=1)
        form_data = {
            'title': 'Test Todo',
            'description': 'Test Description',
            'due_date': yesterday,
            'priority': 'medium',
            'category': self.category.id
        }
        form = TodoForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('due_date', form.errors)
        
    def test_invalid_form_empty_title(self):
        form_data = {
            'title': '',
            'description': 'Test Description',
            'priority': 'medium'
        }
        form = TodoForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('title', form.errors)

class TodoViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.category = TodoCategory.objects.create(name="Test Category")
        self.todo = Todo.objects.create(
            title="Test Todo",
            description="Test Description",
            priority="medium",
            category=self.category
        )
        
    def test_todo_list_view(self):
        response = self.client.get(reverse('todo_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'todo_app/todo_list.html')
        self.assertContains(response, "Test Todo")
        
    def test_todo_detail_view(self):
        response = self.client.get(reverse('todo_detail', args=[self.todo.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.todo.title)
        
    def test_todo_create_view(self):
        response = self.client.get(reverse('todo_create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'todo_app/todo_form.html')
        
        # Test form submission
        tomorrow = timezone.now().date() + datetime.timedelta(days=1)
        todo_data = {
            'title': 'New Test Todo',
            'description': 'New Test Description',
            'due_date': tomorrow,
            'priority': 'high',
            'category': self.category.id
        }
        response = self.client.post(reverse('todo_create'), data=todo_data)
        self.assertEqual(response.status_code, 302)  # Redirect after success
        self.assertTrue(Todo.objects.filter(title='New Test Todo').exists())
        
    def test_todo_update_view(self):
        response = self.client.get(reverse('todo_update', args=[self.todo.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'todo_app/todo_form.html')
        
        # Test form submission
        updated_data = {
            'title': 'Updated Todo',
            'description': self.todo.description,
            'priority': self.todo.priority,
            'category': self.category.id
        }
        response = self.client.post(reverse('todo_update', args=[self.todo.id]), data=updated_data)
        self.assertEqual(response.status_code, 302)  # Redirect after success
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.title, 'Updated Todo')
        
    def test_todo_delete_view(self):
        response = self.client.get(reverse('todo_delete', args=[self.todo.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'todo_app/todo_confirm_delete.html')
        
        # Test deletion
        response = self.client.post(reverse('todo_delete', args=[self.todo.id]))
        self.assertEqual(response.status_code, 302)  # Redirect after success
        self.assertFalse(Todo.objects.filter(id=self.todo.id).exists())
        
    def test_api_todo_toggle(self):
        self.assertFalse(self.todo.completed)
        response = self.client.post(reverse('api_todo_toggle', args=[self.todo.id]))
        self.assertEqual(response.status_code, 200)
        self.todo.refresh_from_db()
        self.assertTrue(self.todo.completed)
        
        # Toggle again
        response = self.client.post(reverse('api_todo_toggle', args=[self.todo.id]))
        self.assertEqual(response.status_code, 200)
        self.todo.refresh_from_db()
        self.assertFalse(self.todo.completed)