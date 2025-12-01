from django.urls import path
from django.contrib.auth import views as auth_views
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
]