#!/usr/bin/env python3
"""Read-only ODX parent/import inventory. Never sends diagnostic requests."""
import argparse
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET


def audit(root):
    nodes = {}
    files = sorted(root.rglob('*.odx-d'))
    all_services = 0
    layer_tags = {'BASE-VARIANT', 'ECU-VARIANT', 'FUNCTIONAL-GROUP', 'PROTOCOL', 'ECU-SHARED-DATA'}
    for path in files:
        tree = ET.parse(path).getroot()
        all_services += len(tree.findall('.//DIAG-SERVICE'))
        for node in tree.iter():
            if node.tag in layer_tags and node.get('ID'):
                identity = node.get('ID')
                if identity in nodes:
                    raise ValueError(f'Duplicate layer ID: {identity}')
                nodes[identity] = (path, node)
    starts = [identity for identity, (_, node) in nodes.items()
              if node.findtext('SHORT-NAME') == 'IC_MID__BO_G4_S18T__EV']
    if len(starts) != 1:
        raise ValueError('Expected one Supra receiver layer')
    queue = starts[:]
    visited = set()
    layers, missing, services = [], [], []
    while queue:
        identity = queue.pop()
        if identity in visited:
            continue
        visited.add(identity)
        path, node = nodes[identity]
        name = node.findtext('SHORT-NAME')
        refs = []
        for tag in ('PARENT-REF', 'IMPORT-REF'):
            for ref in node.findall('.//' + tag):
                target = ref.get('ID-REF')
                refs.append({'kind': tag, 'document': ref.get('DOCREF'), 'resolved': target in nodes})
                if target in nodes:
                    queue.append(target)
                else:
                    missing.append({'from': name, 'kind': tag, 'document': ref.get('DOCREF'), 'id': target})
        own = [{'name': x.findtext('SHORT-NAME'), 'description': x.findtext('LONG-NAME') or ''}
               for x in node.findall('.//DIAG-SERVICE')]
        services.extend(dict(x, layer=name) for x in own)
        layers.append({'name': name, 'kind': node.tag, 'file': str(path.relative_to(root)),
                       'local_service_count': len(own), 'references': refs})
    terms = re.compile(r'bitmap|image|picture|display|head.?up|windshield|anzeige|bild|grafik|graphic|\bhud\b', re.I)
    matches = [x for x in services if terms.search(x['name'] + ' ' + x['description'])]
    return {'files': len(files), 'all_local_services': all_services, 'reachable_layers': len(layers),
            'reachable_local_service_definitions': len(services), 'missing_references': missing,
            'display_term_matches': matches, 'layers': layers,
            'limits': 'Parent/import reachability by exact ID-REF. Not effective service inheritance with exclusion/override evaluation; term search is not proof of absent capabilities. No vehicle I/O.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = audit(args.root)
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'layers'}, indent=2))
