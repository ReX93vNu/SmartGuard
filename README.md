Lab Activity for IPT. System based on the SmartGuard case study

draw.io diagrams link: https://drive.google.com/file/d/18QMbC7gLtjUrL0Np5OaCIQf54-XnfzaX/view?usp=sharing

Queries:


1.

from django.db.models import Max
from smart_sensors.models import Building, SensorReading

for b in Building.objects.annotate(max_s=Max('sensors__readings__current_elec')):
    peak = SensorReading.objects.filter(sensor__building=b, current_elec=b.max_s).first()
    print(f"{b.address}: {b.max_s}kW in {peak.sensor.power_rm if peak else 'N/A'}")


-------------------------------------------------------------------------------------------------------------------------

2.

from django.db.models.functions import ExtractHour
from django.db.models import Count

risks = Anomaly.objects.annotate(h=ExtractHour('timestamp')).values('h').annotate(c=Count('id')).order_by('-c')
for r in risks: print(f"Hour {r['h']}:00 -> {r['c']} alerts")

-------------------------------------------------------------------------------------------------------------------------

3.

sec = Anomaly.objects.filter(building__address__icontains="Sector").count()
plz = Anomaly.objects.filter(building__address__icontains="Plaza").count()
print(f"Sector Buildings: {sec} alerts | Plaza Buildings: {plz} alerts")

-------------------------------------------------------------------------------------------------------------------------

4.

from django.db.models import Min, Avg
start = Anomaly.objects.aggregate(t=Min('timestamp'))['t']
b4 = SensorReading.objects.filter(timestamp__lt=start).aggregate(Avg('current_elec'))['current_elec__avg']
aft = SensorReading.objects.filter(timestamp__gte=start).aggregate(Avg('current_elec'))['current_elec__avg']
print(f"Before: {round(b4 or 0, 2)}kW | After: {round(aft or 0, 2)}kW")

-------------------------------------------------------------------------------------------------------------------------




