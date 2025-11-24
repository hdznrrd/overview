from django.contrib import admin
from django.utils.html import format_html

from .models import Area, Dataset, Location, Relation


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ('name', 'label', 'latitude', 'longitude', 'updated_at')
    search_fields = ('name', 'label', 'description')
    list_filter = ('updated_at',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    list_display = ('name', 'stroke_color', 'fill_color', 'updated_at')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Relation)
class RelationAdmin(admin.ModelAdmin):
    list_display = ('name', 'relation_type', 'color', 'updated_at')
    search_fields = ('name', 'description')
    list_filter = ('relation_type',)
    filter_horizontal = ('locations', 'areas')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Dataset)
class DatasetAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'short_code', 'updated_at')
    search_fields = ('name', 'description', 'slug', 'short_code')
    readonly_fields = (
        'identifier',
        'slug',
        'short_code',
        'created_at',
        'updated_at',
        'short_url_preview',
        'qr_code_preview',
    )
    filter_horizontal = ('locations', 'areas', 'relations')
    fieldsets = (
        (None, {'fields': ('name', 'description')}),
        ('Content', {'fields': ('locations', 'areas', 'relations')}),
        ('Public links', {'fields': ('slug', 'short_code', 'short_url_preview', 'qr_code_preview')}),
        ('Meta', {'fields': ('identifier', 'created_at', 'updated_at')}),
    )

    def short_url_preview(self, obj):
        if not obj.pk:
            return 'Save to generate a URL.'
        return format_html('<a href="{0}" target="_blank">{0}</a>', obj.short_url)

    short_url_preview.short_description = 'Short URL'

    def qr_code_preview(self, obj):
        if not obj.pk:
            return 'Save to generate a QR code.'
        return format_html('<img src="{}" alt="QR code" />', obj.qr_code_data_uri())

    qr_code_preview.short_description = 'QR Code'
