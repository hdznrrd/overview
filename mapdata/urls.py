from django.urls import path

from .views import DatasetApiView, DatasetDetailView, DatasetListView, DatasetShortRedirectView

app_name = 'mapdata'

urlpatterns = [
    path('', DatasetListView.as_view(), name='dataset-list'),
    path('api/datasets/<slug:slug>/', DatasetApiView.as_view(), name='dataset-api'),
    path('s/<str:short_code>/', DatasetShortRedirectView.as_view(), name='dataset-short'),
    path('datasets/<slug:slug>/', DatasetDetailView.as_view(), name='dataset-detail'),
]
