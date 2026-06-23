# Prime Air Drone Logistics

> A last-mile feasibility study for suburban drone delivery in Massachusetts, rendered as an interactive coverage map.

**Result:** A 3-hub network covering 7.9% of Massachusetts (~550,000 residents).
**Stack:** Python, geospatial analysis, Folium, pandas
**Live case study:** https://pranavkaja.vercel.app/projects/prime-air-drone-logistics

## The problem

Where do you put drone hubs to reach the most people within an MK30's 7.5-mile range, and is it even feasible?

## Approach

- Geospatial and demographic analysis to site three hubs (Worcester, Springfield, Cambridge) within the 7.5-mile radius.
- A reproducible coverage model that projects daily package volume from population reach.
- Rendered as an interactive Folium map you can pan and zoom.

## Results

- Three hubs reaching ~550,000 residents, 7.9% of Massachusetts.
- ~1,650 packages/day projected across the network.

## Run it

```bash
git clone https://github.com/PranavKaja/prime-air-coverage.git
cd prime-air-coverage
pip install -r requirements.txt
jupyter notebook   # the map renders inline and exports to HTML
```

## Notes

Public demographic and geographic data. A feasibility study, not an official Amazon project.

---
Part of my [portfolio](https://pranavkaja.vercel.app). Built by Pranav Kaja.
