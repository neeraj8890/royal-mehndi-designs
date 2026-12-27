self.addEventListener('push', function(event) {
    const data = event.data ? event.data.json() : { title: 'Mehndi Gallery', body: 'New Update Available' };
    
    const options = {
        body: data.body,
        vibrate:,
        data: { url: '/' }
    };

    event.waitUntil(
        self.registration.showNotification(data.title, options)
    );
});

self.addEventListener('notificationclick', function(event) {
    event.notification.close();
    event.waitUntil(clients.openWindow('/'));
});
