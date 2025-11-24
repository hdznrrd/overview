from django.test import TestCase
from django.urls import reverse

from .models import Area, Dataset, Location, Relation


class DatasetModelTests(TestCase):
    def test_slug_and_short_code_created(self):
        dataset = Dataset.objects.create(name='Downtown Assets')
        self.assertTrue(dataset.slug.startswith('downtown-assets'))
        self.assertTrue(dataset.short_code)
        self.assertIn(dataset.short_code, dataset.short_url)


class DatasetApiTests(TestCase):
    def setUp(self):
        self.location = Location.objects.create(
            name='HQ',
            label='HQ',
            latitude=48.137154,
            longitude=11.576124,
        )
        self.area = Area.objects.create(
            name='Coverage',
            polygon=[[48.13, 11.57], [48.14, 11.57], [48.14, 11.58]],
        )
        self.relation = Relation.objects.create(
            name='Link',
            path=[[48.137154, 11.576124], [48.14, 11.58]],
        )
        self.relation.locations.add(self.location)
        self.dataset = Dataset.objects.create(name='Test Set')
        self.dataset.locations.add(self.location)
        self.dataset.areas.add(self.area)
        self.dataset.relations.add(self.relation)

    def test_dataset_payload_structure(self):
        url = reverse('mapdata:dataset-api', args=[self.dataset.slug])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload['meta']['name'], 'Test Set')
        self.assertEqual(len(payload['locations']), 1)
        self.assertEqual(len(payload['areas']), 1)
        self.assertEqual(len(payload['relations']), 1)

# Create your tests here.
