"""Simulated combo enrichment. Official source files remain unchanged."""
import json
from pathlib import Path
METADATA=json.loads((Path(__file__).parent/'data'/'combo_metadata.json').read_text(encoding='utf-8'))
def enrich(d):
    if not d['name'].endswith(' (Combo)'): return d
    base=d['name'][:-8]
    sides=METADATA[base]
    components=[dict(name=base,quantity='1 portion',diet=d['diet'],jain=d['jain'],allergens=list(d['allergens'])),*sides]
    return dict(d,combo_components=components,combo_source='simulated',allergens=sorted({a for c in components for a in c['allergens']}),jain=all(c['jain'] for c in components))
