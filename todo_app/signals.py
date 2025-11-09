from django.db.models.signals import post_save, pre_delete
from django.dispatch import receiver
from .models import Todo, TodoCategory

@receiver(post_save, sender=Todo)
def todo_saved_handler(sender, instance, created, **kwargs):
    """
    Handle actions when a Todo is saved
    """
    if created:
        # You could add logging here or other actions when a new Todo is created
        pass
    else:
        # You could add actions when a Todo is updated
        pass

@receiver(pre_delete, sender=Todo)
def todo_pre_delete_handler(sender, instance, **kwargs):
    """
    Handle actions before a Todo is deleted
    """
    # You could add cleanup operations or logging before deletion
    pass
