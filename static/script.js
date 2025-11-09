$(document).ready(function() {
    // Toggle todo completion status
    $(document).on('click', '.toggle-todo', function() {
        const todoId = $(this).data('id');
        const todoItem = $(this).closest('.task-row');
        
        $.ajax({
            url: `/todos/api/todo/${todoId}/toggle/`,
            type: 'POST',
            headers: {
                'X-CSRFToken': getCookie('csrftoken')
            },
            success: function(response) {
                if (response.completed) {
                    $(todoItem).addClass('completed');
                    $(todoItem).removeClass('overdue');
                    $(todoItem).find('.card-title').addClass('text-muted text-decoration-line-through');
                    $(todoItem).find('.card-text').addClass('text-muted');
                    $(todoItem).find('.toggle-todo').html('<i class="fas fa-check-circle"></i> Completed');
                } else {
                    $(todoItem).removeClass('completed');
                    $(todoItem).find('.card-title').removeClass('text-muted text-decoration-line-through');
                    $(todoItem).find('.card-text').removeClass('text-muted');
                    $(todoItem).find('.toggle-todo').html('<i class="far fa-circle"></i> Mark Complete');
                    
                    // Check if the todo is overdue
                    if ($(todoItem).data('overdue') === true) {
                        $(todoItem).addClass('overdue');
                    }
                }
                
                // Update dashboard stats
                if (response.stats) {
                    updateStats(response.stats);
                }
                
                // Show notification
                showNotification(response.completed ? 'Task completed!' : 'Task reopened!');
            },
            error: function() {
                showNotification('Error updating task status', 'error');
            }
        });
    });
    
    // Handle filter form submission
    $('#filter-form').on('submit', function(e) {
        e.preventDefault();
        
        // Get filter values
        const status = $('select[name="status"]').val();
        const category = $('select[name="category"]').val();
        const priority = $('select[name="priority"]').val();
        const search = $('#search-todo').val(); // Use the specific search input ID
        
        // Show loading indicator
        $('#tasks-container').html('<div class="text-center my-5"><div class="spinner-border" role="status"><span class="visually-hidden">Loading...</span></div></div>');
        
        // Send filter request
        $.ajax({
            url: '/todos/api/tasks/filter/',
            type: 'GET',
            data: {
                status: status,
                category: category,
                priority: priority,
                search: search
            },
            success: function(response) {
                // If no tasks found
                if (response.tasks.length === 0) {
                    $('#tasks-container').html('<div class="alert alert-info my-3">No tasks found matching your filters.</div>');
                    $('.tasks-count').text('0 tasks');
                    return;
                }
                
                // Ensure the task list container is visible
                $('#tasks-container').show();
                
                // Build task list HTML from response
                let tasksHtml = '';
                response.tasks.forEach(task => {
                    tasksHtml += buildTaskHtml(task);
                });
                
                // Update the task list
                $('#tasks-container').html(tasksHtml);
                
                // Update task count
                $('.tasks-count').text(response.tasks.length + ' tasks');
                
                // Re-initialize any interactive elements
                $('[data-bs-toggle="tooltip"]').tooltip();
                
                // Update stats if available
                if (response.stats) {
                    updateStats(response.stats);
                }
            },
            error: function() {
                $('#tasks-container').html('<div class="alert alert-danger my-3">Error loading tasks. Please try again.</div>');
                showNotification('Error loading tasks', 'error');
            }
        });
    });
    
    // Alternative implementation if you're using server-side rendering for filters
    // This will ensure the task list is visible after the page reloads with filters
    if (window.location.search.includes('filter=true') || 
        window.location.search.includes('status=') || 
        window.location.search.includes('category=') || 
        window.location.search.includes('priority=') || 
        window.location.search.includes('search=')) {
        
        // Ensure task list is visible
        $('#tasks-container').show();
        
        // If no tasks are showing, display a message
        if ($('#tasks-container .task-row').length === 0) {
            $('#tasks-container').html('<div class="alert alert-info my-3">No tasks found matching your filters.</div>');
        }
    }
    
    // Helper function to build task HTML
    function buildTaskHtml(task) {
        const completed = task.completed ? 'completed' : '';
        const overdue = (!task.completed && task.overdue) ? 'overdue' : '';
        
        return `
            <div class="task-row ${completed} ${overdue}" data-id="${task.id}" data-overdue="${task.overdue ? 'true' : 'false'}">
                <div class="card mb-2">
                    <div class="card-body d-flex justify-content-between align-items-center">
                        <div>
                            <h5 class="card-title ${task.completed ? 'text-muted text-decoration-line-through' : ''}">${task.title}</h5>
                            <p class="card-text ${task.completed ? 'text-muted' : ''}">
                                ${task.description || ''}
                                <small class="text-muted d-block">Due: ${task.due_date || 'No due date'}</small>
                            </p>
                        </div>
                        <div class="d-flex align-items-center">
                            <div class="category-cell me-3" data-category="${task.category}" data-category-id="${task.category_id}" data-category-color="${task.category_color}">
                                ${displayCategory(task.category, task.category_color)}
                            </div>
                            <div class="priority-cell me-3">
                                ${getPriorityBadge(task.priority)}
                            </div>
                            <button class="btn btn-sm toggle-todo" data-id="${task.id}">
                                ${task.completed ? '<i class="fas fa-check-circle"></i> Completed' : '<i class="far fa-circle"></i> Mark Complete'}
                            </button>
                            <div class="dropdown ms-2">
                                <button class="btn btn-sm btn-outline-secondary dropdown-toggle" type="button" data-bs-toggle="dropdown">
                                    <i class="fas fa-ellipsis-v"></i>
                                </button>
                                <ul class="dropdown-menu dropdown-menu-end">
                                    <li><a class="dropdown-item edit-task" href="#" data-id="${task.id}"><i class="fas fa-edit"></i> Edit</a></li>
                                    <li><a class="dropdown-item delete-task" href="#" data-id="${task.id}"><i class="fas fa-trash"></i> Delete</a></li>
                                </ul>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }
    
    // Helper function to get priority badge HTML
    function getPriorityBadge(priority) {
        const badges = {
            'high': '<span class="badge bg-danger">High</span>',
            'medium': '<span class="badge bg-warning text-dark">Medium</span>',
            'low': '<span class="badge bg-info text-dark">Low</span>',
            'none': '<span class="badge bg-secondary">None</span>'
        };
        
        return badges[priority?.toLowerCase()] || badges.none;
    }
    
    // Function to display category with appropriate formatting
    function displayCategory(category, categoryColor) {
        // If category is undefined, null, or empty string, display dash
        if (!category || category === "") {
            return "<span class='text-muted'>—</span>";
        }
        
        // Get the color for this category (default to gray if not provided)
        const color = categoryColor || "#999999";
        
        // Return a styled badge for the category
        return `<span class="badge category-badge" style="background-color: ${color};">${category}</span>`;
    }
    
    // Make the "Apply Filters" button work with AJAX
    $('#apply-filters').on('click', function() {
        $('#filter-form').submit();
    });
    
    // Make the Reset button work properly
    $('#reset-filters').on('click', function() {
        // Reset all form fields
        $('select[name="status"]').val('all');
        $('select[name="category"]').val('');
        $('select[name="priority"]').val('');
        $('#search-todo').val('');  // Clear the search input
        
        // Submit the form to reload with default values
        $('#filter-form').submit();
    });
    
    // Filter form submission for select fields
    $('#filter-form select').on('change', function() {
        $(this).closest('form').submit();
    });
    
    // Search input - search on enter key press
    $('#search-todo').on('keypress', function(e) {
        if (e.which === 13) {
            e.preventDefault();
            $('#filter-form').submit();
        }
    });
    
    // Function to update dashboard stats
    function updateStats(stats) {
        $('#total-count').text(stats.total);
        $('#completed-count').text(stats.completed);
        $('#active-count').text(stats.active);
        $('#overdue-count').text(stats.overdue);
        
        // Update progress bar if it exists
        const progressBar = $('.progress-bar');
        if (progressBar.length > 0) {
            const completionPercentage = stats.total > 0 ? (stats.completed / stats.total) * 100 : 0;
            progressBar.css('width', `${completionPercentage}%`);
            progressBar.text(`${Math.round(completionPercentage)}%`);
        }
    }
    
    // Function to show notification
    function showNotification(message, type = 'success') {
        const notification = $(`<div class="alert alert-${type} notification">${message}</div>`);
        $('body').append(notification);
        
        // Fade in
        setTimeout(() => {
            notification.addClass('show');
        }, 10);
        
        // Fade out and remove
        setTimeout(() => {
            notification.removeClass('show');
            setTimeout(() => {
                notification.remove();
            }, 300);
        }, 3000);
    }
    
    // Function to get CSRF token from cookies
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
    
    // Due date validation
    const dueDateInput = $('input[name="due_date"]');
    if (dueDateInput.length > 0) {
        const today = new Date().toISOString().split('T')[0];
        dueDateInput.attr('min', today);
    }
    
    // Initialize tooltips
    $('[data-bs-toggle="tooltip"]').tooltip();
    
    // Initialize all category displays on page load
    $('.category-cell').each(function() {
        const categoryValue = $(this).data('category') || "";
        const categoryColor = $(this).data('category-color') || "";
        $(this).html(displayCategory(categoryValue, categoryColor));
    });
    
    // Handle category display in the tasks table
    $('.task-row').each(function() {
        const categoryCell = $(this).find('.category-cell');
        const categoryValue = categoryCell.data('category') || "";
        const categoryColor = categoryCell.data('category-color') || "";
        categoryCell.html(displayCategory(categoryValue, categoryColor));
    });
    
    // Delete confirmation with AJAX
    $('#delete-form').on('submit', function(e) {
        e.preventDefault();
        
        $.ajax({
            url: `/todos/todo/${todo_id}/delete/`,  // Using the same URL pattern as in the other code
            type: 'POST',
            headers: {
                'X-CSRFToken': getCookie('csrftoken')
            },
            success: function(response) {
                // Show success notification
                showNotification('Task deleted successfully!');
                
                // Redirect to todo list after a short delay
                setTimeout(function() {
                    window.location.href = "{% url 'todo_list' %}";
                }, 1000);
            },
            error: function(xhr, status, error) {
                console.error('Error details:', xhr.responseText);
                showNotification('Error deleting task. Please try again.', 'danger');
            }
        });
    });
    
    // Handle the delete button in the modal confirmation dialog
    $('.delete-confirm-btn').on('click', function() {
        $('#delete-form').submit();
    });
    
    // Handle the cancel button in the modal
    $('.delete-cancel-btn').on('click', function() {
        $('#delete-confirmation-modal').modal('hide');
    });
    
    // Handle the delete button in the task list
    $(document).on('click', '.delete-task', function(e) {
        e.preventDefault();
        const todoId = $(this).data('id');
        
        // Show confirmation dialog
        $('#delete-confirmation-modal').modal('show');
        
        // Store the task ID for the delete operation
        todo_id = todoId;
    });
    
    // Handle the dialog shown in the screenshot
    $(document).on('click', '.ok-btn', function() {
        $('#delete-form').submit();
    });
    
    $(document).on('click', '.cancel-btn', function() {
        // Hide the dialog
        $('#delete-confirmation-modal').modal('hide');
    });
});