---
title: "Opportunities"
---

# Internships, Fellowships & More

Internships, fellowships, postdoc positions and schools in quantum computing
and computational science, collected for students and early-career
researchers. QC4PDE does not run these programs: deadlines and eligibility
change, so check each program's page before applying.

<p><a class="btn" href="https://github.com/qc4pde/qc4pde.github.io/issues/new?template=opportunity-request.yml">Suggest an opportunity</a></p>

Click a section to see its opportunities.

{% assign today = site.time | date: "%Y-%m-%d" %}
{%- assign types = "internship|Internships,fellowship|Fellowships,postdoc|Postdoctoral positions,school|Schools and training" | split: "," -%}
{%- for t in types -%}
{%- assign key = t | split: "|" | first -%}
{%- assign label = t | split: "|" | last -%}
{%- assign group = site.data.opportunities | where: "type", key | sort: "deadline", "last" -%}
{%- if group.size > 0 %}

<details class="opp-group">
<summary><h2 id="{{ key }}" class="opp-section">{{ label }} <span class="opp-count">({{ group.size }})</span></h2></summary>
<div class="editions">
{%- for o in group -%}{%- if o.deadline and o.deadline >= today %}
{% include opportunity.html o=o today=today %}
{%- endif -%}{%- endfor -%}
{%- for o in group -%}{%- unless o.deadline and o.deadline >= today %}
{% include opportunity.html o=o today=today %}
{%- endunless -%}{%- endfor %}
</div>
<p class="opp-top"><a href="#top">↑ Back to top</a></p>
</details>
{%- endif -%}
{%- endfor %}

*Last checked: December 12, 2026.*
