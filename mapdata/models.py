from __future__ import annotations

import base64
import secrets
import uuid
from io import BytesIO
from typing import Any

import qrcode
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


def _generate_short_code(length: int = 8) -> str:
    alphabet = '23456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
    return ''.join(secrets.choice(alphabet) for _ in range(length))


class TimestampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Location(TimestampedModel):
    name = models.CharField(max_length=120)
    label = models.CharField(max_length=120, blank=True)
    description = models.TextField(blank=True)
    latitude = models.FloatField()
    longitude = models.FloatField()
    icon_url = models.URLField(blank=True)

    def __str__(self) -> str:
        return self.name


class Area(TimestampedModel):
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    polygon = models.JSONField(
        help_text='List of [lat, lng] pairs describing the polygon vertices.',
    )
    stroke_color = models.CharField(max_length=20, default='#ff0000')
    fill_color = models.CharField(max_length=20, default='#ffcccc')
    fill_opacity = models.FloatField(default=0.35)

    def clean(self) -> None:
        super().clean()
        if not isinstance(self.polygon, list):
            raise ValidationError('Polygon must be a list of coordinates.')

    def __str__(self) -> str:
        return self.name


class Relation(TimestampedModel):
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    relation_type = models.CharField(
        max_length=50,
        choices=(
            ('connection', 'Connection'),
            ('route', 'Route'),
            ('group', 'Group'),
        ),
        default='connection',
    )
    color = models.CharField(max_length=20, default='#0044ff')
    weight = models.PositiveIntegerField(default=3)
    path = models.JSONField(
        blank=True,
        null=True,
        help_text='Optional list of [lat, lng] pairs for drawing a line.',
    )
    locations = models.ManyToManyField(Location, blank=True, related_name='relations')
    areas = models.ManyToManyField(Area, blank=True, related_name='relations')

    def __str__(self) -> str:
        return self.name


class Dataset(TimestampedModel):
    identifier = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    slug = models.SlugField(max_length=160, unique=True, blank=True)
    short_code = models.CharField(max_length=16, unique=True, blank=True)
    locations = models.ManyToManyField(Location, blank=True, related_name='datasets')
    areas = models.ManyToManyField(Area, blank=True, related_name='datasets')
    relations = models.ManyToManyField(Relation, blank=True, related_name='datasets')

    class Meta:
        ordering = ['name']

    def __str__(self) -> str:
        return self.name

    def save(self, *args: Any, **kwargs: Any) -> None:
        if not self.slug:
            base_slug = slugify(self.name) or _generate_short_code(6)
            slug = base_slug
            counter = 1
            while Dataset.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base_slug}-{counter}'
                counter += 1
            self.slug = slug
        if not self.short_code:
            code = _generate_short_code()
            while Dataset.objects.filter(short_code=code).exclude(pk=self.pk).exists():
                code = _generate_short_code()
            self.short_code = code
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse('mapdata:dataset-detail', args=[self.slug])

    @property
    def short_url(self) -> str:
        path = reverse('mapdata:dataset-short', args=[self.short_code])
        return f'{settings.SITE_BASE_URL.rstrip("/")}{path}'

    def qr_code_data_uri(self) -> str:
        qr = qrcode.QRCode(
            version=1,
            box_size=6,
            border=2,
        )
        qr.add_data(self.short_url)
        qr.make(fit=True)
        img = qr.make_image(fill_color='black', back_color='white')
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        encoded = base64.b64encode(buffer.getvalue()).decode('ascii')
        return f'data:image/png;base64,{encoded}'
