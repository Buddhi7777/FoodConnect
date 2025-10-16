document.addEventListener('DOMContentLoaded', function() {
    if (typeof io === 'undefined') {
        console.error('Socket.IO not loaded');
        return;
    }

    const socket = io();
    const notificationsList = document.getElementById('notifications-list');
    const notificationCount = document.getElementById('notification-count');

    socket.on('connect', function() {
        console.log('WebSocket connected');
    });

    socket.on('new_notification', function(data) {
        console.log('New notification received:', data);
        loadNotifications();
        
        const toastHtml = `
            <div class="position-fixed top-0 end-0 p-3" style="z-index: 9999">
                <div class="toast show" role="alert">
                    <div class="toast-header bg-success text-white">
                        <strong class="me-auto">${data.title}</strong>
                        <button type="button" class="btn-close btn-close-white" data-bs-dismiss="toast"></button>
                    </div>
                    <div class="toast-body">
                        ${data.message}
                    </div>
                </div>
            </div>
        `;
        
        const toastContainer = document.createElement('div');
        toastContainer.innerHTML = toastHtml;
        document.body.appendChild(toastContainer);
        
        setTimeout(() => {
            toastContainer.remove();
        }, 5000);
    });

    async function loadNotifications() {
        try {
            const response = await fetch('/notifications');
            
            if (!response.ok || response.redirected) {
                return;
            }
            
            const notifications = await response.json();
            
            if (notifications.length === 0) {
                notificationsList.innerHTML = '<li class="dropdown-item text-center text-muted">No notifications</li>';
                notificationCount.style.display = 'none';
                return;
            }
            
            const unreadCount = notifications.filter(n => !n.is_read).length;
            if (unreadCount > 0) {
                notificationCount.textContent = unreadCount;
                notificationCount.style.display = 'inline-block';
            } else {
                notificationCount.style.display = 'none';
            }
            
            notificationsList.innerHTML = '';
            
            notifications.forEach(notification => {
                const li = document.createElement('li');
                li.className = `notification-item ${!notification.is_read ? 'unread' : ''}`;
                li.innerHTML = `
                    <div class="dropdown-item">
                        <strong>${notification.title}</strong>
                        <p class="mb-1 small">${notification.message}</p>
                        <small class="text-muted">${notification.created_at}</small>
                    </div>
                `;
                
                li.addEventListener('click', async () => {
                    if (!notification.is_read) {
                        await fetch(`/notifications/${notification.id}/read`, {
                            method: 'POST'
                        });
                        loadNotifications();
                    }
                });
                
                notificationsList.appendChild(li);
            });
        } catch (error) {
            console.error('Error loading notifications:', error);
        }
    }

    loadNotifications();
    setInterval(loadNotifications, 30000);
});
