from django.contrib import admin
from .models import Site, Batch, Sample, InspectionItem, Measurement, Standard, Report


@admin.register(Site)
class SiteAdmin(admin.ModelAdmin):
    list_display = ["name", "type", "location", "created_at"]
    list_filter = ["type"]


@admin.register(Batch)
class BatchAdmin(admin.ModelAdmin):
    list_display = ["batch_no", "rice_variety", "origin", "harvest_date", "created_by", "created_at"]
    list_filter = ["rice_variety", "harvest_date"]
    search_fields = ["batch_no", "rice_variety"]


class MeasurementInline(admin.TabularInline):
    model = Measurement
    extra = 0
    readonly_fields = ["created_at"]


@admin.register(Sample)
class SampleAdmin(admin.ModelAdmin):
    list_display = ["sample_no", "batch", "site", "status", "test_date"]
    list_filter = ["status", "site", "test_date"]
    search_fields = ["sample_no"]
    inlines = [MeasurementInline]


@admin.register(InspectionItem)
class InspectionItemAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "unit", "category", "sort_order"]
    list_filter = ["category"]


@admin.register(Measurement)
class MeasurementAdmin(admin.ModelAdmin):
    list_display = ["sample", "item", "raw_value", "is_abnormal"]
    list_filter = ["is_abnormal", "item__category"]


@admin.register(Standard)
class StandardAdmin(admin.ModelAdmin):
    list_display = ["item", "grade_name", "min_value", "max_value"]
    list_filter = ["grade_name", "item__category"]


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ["sample", "grade", "generated_at"]
    readonly_fields = ["generated_at"]
