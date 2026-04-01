import os
import django
import random
from datetime import timedelta
from django.utils import timezone

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings') 
django.setup()

from django.contrib.auth.models import User
from smart_sensors.models import Building, Sensor, SensorReading, Anomaly

def populate_historical_data():
    print("Reseting database for historical simulation...")
    Anomaly.objects.all().delete()
    SensorReading.objects.all().delete()
    Sensor.objects.all().delete()
    Building.objects.all().delete()

    manager, _ = User.objects.get_or_create(username='admin_manager')
    
    # 1. Create Buildings
    buildings = [Building.objects.create(manager=manager, address=f"Sector {i} Plaza") for i in range(1, 4)]
    
    # 2. Create Sensors
    sensors = []
    for b in buildings:
        for j in range(1, 3):
            sensors.append(Sensor.objects.create(building=b, power_rm=f"Suite {100*j + random.randint(1,20)}"))

    # 3. Time Simulation Settings
    now = timezone.now()
    days_to_simulate = 30
    
    print(f"Simulating {days_to_simulate} days of hourly data...")

    for s in sensors:
        total_elec_for_sensor = 0
        reading_count = 0
        
        # Track "Today's" highs (the current simulation day)
        highest_t_today = 0
        highest_e_today = 0

        for day_offset in range(days_to_simulate):
            # Move backwards from today
            current_date = now - timedelta(days=day_offset)
            
            for hour in range(24):
                # Create a specific timestamp for this hour
                simulated_time = current_date.replace(hour=hour, minute=0, second=0, microsecond=0)
                
                # Normal operational ranges
                temp = random.uniform(21.0, 28.0)
                elec = random.uniform(15.0, 40.0)
                
                # Randomly inject spikes (Anomalies)
                if random.random() > 0.99: 
                    temp += random.uniform(15, 25)
                    elec += random.uniform(40, 60)

                # Save the reading with the MANUALLY overridden timestamp
                r = SensorReading(
                    sensor=s,
                    current_elec=round(elec, 2),
                    current_temp=round(temp, 2)
                )
                r.save()
                # Overwrite the auto_now_add field
                SensorReading.objects.filter(id=r.id).update(timestamp=simulated_time)

                # If it's a spike, create a matched Anomaly
                if temp > 38 or elec > 75:
                    a = Anomaly.objects.create(
                        sensor=s,
                        building=s.building,
                        a_type="Critical Spike" if temp > 38 else "Power Surge",
                        detected_value=round(temp if temp > 38 else elec, 2)
                    )
                    Anomaly.objects.filter(id=a.id).update(timestamp=simulated_time)

                # Accumulate for averages
                total_elec_for_sensor += elec
                reading_count += 1
                
                # Only track highs for "Today" (the most recent day in simulation)
                if day_offset == 0:
                    highest_t_today = max(highest_t_today, temp)
                    highest_e_today = max(highest_e_today, elec)

        # Update Sensor with stats
        s.highest_temp = round(highest_t_today, 2)
        s.highest_elec = round(highest_e_today, 2)
        s.ave_elec = round(total_elec_for_sensor / reading_count, 2)
        s.save()

    # 4. Update Buildings with Average Monthly Elec
    for b in buildings:
        # Get all readings for all sensors in this building
        all_readings = SensorReading.objects.filter(sensor__building=b)
        total_b_elec = sum(r.current_elec for r in all_readings)
        if all_readings.count() > 0:
            b.ave_monthly_elec = round(total_b_elec / 30, 2) # Monthly total / 30 days
            b.save()

    print("\nSimulation Complete!")
    print(f"Total Readings: {SensorReading.objects.count()}")
    print(f"Total Anomalies: {Anomaly.objects.count()}")

if __name__ == "__main__":
    populate_historical_data()