from django.contrib import admin
from .models import Building, Sensor, SensorReading, Anomaly

@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    list_display = ('address', 'manager', 'ave_monthly_elec')
    list_filter = ('manager',)

@admin.register(Sensor)
class SensorAdmin(admin.ModelAdmin):
    list_display = ('power_rm', 'building', 'highest_temp', 'highest_elec')
    list_filter = ('building',)
    search_fields = ('power_rm',)

@admin.register(SensorReading)
class SensorReadingAdmin(admin.ModelAdmin):
    list_display = ('sensor', 'current_elec', 'current_temp', 'timestamp')
    list_filter = ('sensor', 'timestamp')
    date_hierarchy = 'timestamp'

@admin.register(Anomaly)
class AnomalyAdmin(admin.ModelAdmin):
    list_display = ('a_type', 'sensor', 'building', 'detected_value', 'timestamp')
    list_filter = ('a_type', 'building')
    readonly_fields = ('timestamp',)
