"""Build the standalone Yamato exhibit using the fleet's shared sea and vendor modules."""
import argparse
import json
import re

try:
    from export_core import ROOT, embed, write_exhibit
except ImportError:  # imported as tools.export_yamato
    from tools.export_core import ROOT, embed, write_exhibit


def export(reference=False):
    name = 'yamato-reference' if reference else 'yamato'
    page = (ROOT/(name+'.html')).read_text()
    page = re.sub(r'<a\b[^>]*\bdata-online\b[^>]*>.*?</a>', '', page)
    assets = {'yamato.glb': embed(ROOT/'runtime'/name/'yamato.glb'),
              'exhaust-tile.png': embed(ROOT/'runtime/fleet/exhibit/exhaust-tile.png')}
    catalog = json.loads((ROOT/'runtime/fleet/catalog.json').read_text())
    finish = catalog['surfaceFinish']
    fleet_assets = {
        'models': {key:catalog['models'][key] for key in ('haruna','detail_haruna')},
        'articulation': {'haruna':catalog['articulation']['haruna']},
        'surfaceFinish': {**finish, 'images':{'haruna':finish['images']['haruna']},
                          'ships':{'haruna':finish['ships']['haruna']}},
    }
    write_exhibit(page, ROOT/'dist'/(name+'.html'), 'yamato-assets', assets, fleet_assets)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference', action='store_true', help='export the dual-source model')
    export(parser.parse_args().reference)

