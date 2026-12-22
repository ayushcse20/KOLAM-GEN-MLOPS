"""Run: python test_templates.py"""
from template_kolam import generate, STYLES
from template_validator import validate
from kolam_templates import load_templates
from kolam_rules import variation
import numpy as np

cases=0
for family in ('sikku','pulli','padi'):
    for seed in range(12):
        template=next(t for t in load_templates().values() if t.family==family)
        r=validate(variation(template,seed))
        assert r['valid'], (family,seed,r)
        for style in STYLES:
            out=generate(family,seed,style,512)
            assert out['image'].shape==(512,512,3)
            assert out['validation']['valid']
            cases+=1
print(f'PASS: {cases} template/seed/style render configurations')
