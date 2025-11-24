from __future__ import annotations

from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views import View
from django.views.generic import TemplateView

from .models import Area, Dataset, Location, Relation


def _serialize_location(location: Location) -> dict:
    return {
        'id': location.id,
        'name': location.name,
        'label': location.label or location.name,
        'description': location.description,
        'lat': location.latitude,
        'lng': location.longitude,
        'iconUrl': location.icon_url,
    }


def _serialize_area(area: Area) -> dict:
    return {
        'id': area.id,
        'name': area.name,
        'description': area.description,
        'polygon': area.polygon,
        'strokeColor': area.stroke_color,
        'fillColor': area.fill_color,
        'fillOpacity': area.fill_opacity,
    }


def _serialize_relation(relation: Relation) -> dict:
    return {
        'id': relation.id,
        'name': relation.name,
        'description': relation.description,
        'type': relation.relation_type,
        'color': relation.color,
        'weight': relation.weight,
        'path': relation.path,
        'locations': list(relation.locations.values_list('id', flat=True)),
        'areas': list(relation.areas.values_list('id', flat=True)),
    }


def build_dataset_payload(dataset: Dataset) -> dict:
    return {
        'meta': {
            'id': str(dataset.identifier),
            'name': dataset.name,
            'description': dataset.description,
            'slug': dataset.slug,
            'shortCode': dataset.short_code,
            'shortUrl': dataset.short_url,
        },
        'locations': [_serialize_location(loc) for loc in dataset.locations.all().order_by('name')],
        'areas': [_serialize_area(ar) for ar in dataset.areas.all().order_by('name')],
        'relations': [_serialize_relation(rel) for rel in dataset.relations.all().order_by('name')],
    }


class DatasetListView(TemplateView):
    template_name = 'mapdata/dataset_list.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['datasets'] = Dataset.objects.all().order_by('name')
        return context


class DatasetDetailView(TemplateView):
    template_name = 'mapdata/dataset_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        dataset = get_object_or_404(Dataset, slug=self.kwargs['slug'])
        context['dataset'] = dataset
        api_url = reverse('mapdata:dataset-api', args=[dataset.slug])
        context['dataset_api_url'] = self.request.build_absolute_uri(api_url)
        context['dataset_qr_data_uri'] = dataset.qr_code_data_uri()
        return context


class DatasetApiView(View):
    def get(self, request: HttpRequest, slug: str) -> JsonResponse:
        dataset = get_object_or_404(
            Dataset.objects.prefetch_related(
                'locations',
                'areas',
                'relations',
                'relations__locations',
                'relations__areas',
            ),
            slug=slug,
        )
        payload = build_dataset_payload(dataset)
        return JsonResponse(payload)


class DatasetShortRedirectView(View):
    def get(self, request: HttpRequest, short_code: str) -> HttpResponse:
        dataset = get_object_or_404(Dataset, short_code=short_code)
        return redirect(dataset.get_absolute_url())
