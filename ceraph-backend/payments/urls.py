from django.urls import path

from . import views

app_name = 'payments'

urlpatterns = [
    path('rails/', views.rail_status, name='rail-status'),
    path('quotes/', views.create_quote, name='create-quote'),
    path('transfers/', views.create_transfer, name='create-transfer'),
]
