import csv, random, math  # Write tables, sample weather and compute probabilities.
from datetime import date, timedelta  # Advance one day at a time.

r = random.Random(42)  # A fixed seed reproduces the same simulation.
def event(z):
    return int(r.random() < 1/(1+math.exp(-z)))  # Draw a yes/no outcome from a sigmoid.

sites = []  # Keep geography and population stable for each site.
for i in range(30):
    sites.append((f"S{i+1:02}", r.randint(0,50), r.randint(100,10000), round(r.uniform(.1,.95),2)))

with open("hazards.csv","w",newline="") as f:
    out = csv.writer(f)  # Convert lists into CSV rows.
    out.writerow("date site rain_mm soil_pct river_pct slope_deg population vulnerability flood landslide".split())
    for day in range(730):  # Two non-leap years.
        d = date(2022,1,1)+timedelta(days=day)
        wet = 6 <= d.month <= 9  # Simulate a rainy season.
        for site,slope,pop,v in sites:
            rain = min(200,round(r.expovariate(1/(52 if wet else 15))))  # Forecast precipitation.
            soil = min(100,round(r.uniform(10,70)+20*wet+.12*rain))  # Current saturation proxy.
            river = min(130,round(r.uniform(10,80)+25*wet+.16*rain))  # Percent of bankfull stage.
            flood = event(-8+.033*rain+.022*soil+.062*river-.035*slope)  # High water favors flooding.
            slide = event(-9+.03*rain+.045*soil+.105*slope)  # Steep wet ground favors slides.
            out.writerow([d,site,rain,soil,river,slope,pop,v,flood,slide])  # Save both future outcomes.
