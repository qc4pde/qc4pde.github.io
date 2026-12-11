---
title: "Members"
---

{% assign members = site.data.members %}
{% assign institutions = members | map: "affiliation" | uniq %}

# QC4PDE Members

QC4PDE brings together {{ members.size }} researchers from
{{ institutions.size }} institutions across academia, national laboratories,
and industry. Membership is open to anyone working on quantum computing for
PDEs: see [how to join](../index.html#join).

{%- assign sectors = "academia|Academia,lab|National laboratories,industry|Industry" | split: "," -%}
{%- for s in sectors -%}
{%- assign key = s | split: "|" | first -%}
{%- assign label = s | split: "|" | last -%}
{%- assign group = members | where: "sector", key -%}
{%- if group.size > 0 %}

<h2 id="{{ key }}">{{ label }}</h2>
<div class="people compact">
{%- for m in group %}
<div class="person"><div class="name">{{ m.name }}</div><div class="affil">{{ m.affiliation }}</div></div>
{%- endfor %}
</div>
{%- endif -%}
{%- endfor %}
