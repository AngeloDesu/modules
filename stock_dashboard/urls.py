from django.urls import path
from . import views

urlpatterns = [
    # # demo dashboard
    # path("", views.demo_dashboard, name="dashboard"),
    # stock monitoring
    path("", views.stockm_dashboard, name="stockm-dashboard"),

    # supplier evaluation list + submit
    path("suppliers/", views.supplier_list, name="supplier-list"),
    path("suppliers/<int:pk>/", views.supplier_detail, name="supplier-detail"),
    path("suppliers/<int:pk>/edit/", views.supplier_edit, name="supplier-edit"),
    path("suppliers/<int:pk>/delete/", views.supplier_delete, name="supplier-delete"),
    # notifications and procurement reports
    path("notifications/", views.notifications, name="notifications"),
    path("notifications/mark-read/<int:pk>/", views.mark_notification_read, name="notifications-mark-read"),
    path("notifications/mark-unread/<int:pk>/", views.mark_notification_unread, name="notifications-mark-unread"),
    path("notifications/mark-all-read/", views.mark_all_notifications_read, name="notifications-mark-all-read"),
    path("procurements/", views.procurements, name="procurements"),
]