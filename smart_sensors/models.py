from django.db import models
from django.contrib.auth.models import User  # Using the default User

# 1. Building Model
class Building(models.Model):
    # Link to the default Django User
    manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='managed_buildings')
    address = models.TextField()
    ave_monthly_elec = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)

    def __str__(self):
        return f"Building at {self.address[:30]}"

# 2. Sensor Model
class Sensor(models.Model):
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='sensors')
    power_rm = models.CharField(max_length=100)
    
    # Historical records for the current day
    highest_elec = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    highest_temp = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    ave_elec = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    ave_temp = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)

    def __str__(self):
        return f"Sensor {self.id} ({self.power_rm})"

# 3. Sensor Readings (Hourly records)
class SensorReading(models.Model):
    sensor = models.ForeignKey(Sensor, on_delete=models.CASCADE, related_name='readings')
    current_elec = models.DecimalField(max_digits=10, decimal_places=2)
    current_temp = models.DecimalField(max_digits=5, decimal_places=2)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Reading for {self.sensor.power_rm} at {self.timestamp}"

# 4. Anomaly Model
class Anomaly(models.Model):
    sensor = models.ForeignKey(Sensor, on_delete=models.CASCADE)
    building = models.ForeignKey(Building, on_delete=models.CASCADE)
    a_type = models.CharField(max_length=50) 
    detected_value = models.DecimalField(max_digits=10, decimal_places=2)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Anomalies"
