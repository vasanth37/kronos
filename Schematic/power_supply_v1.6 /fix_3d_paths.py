"""Re-point KiCad 'kicad-embed://' 3D model links back to the stock KiCad library.

Usage (close the board in KiCad first, keep a backup):
    python fix_3d_paths.py power_supply_v1.6.kicad_pcb

For every footprint whose model is kicad-embed://NAME.step and whose footprint
comes from a stock library (e.g. Capacitor_SMD:...), the link becomes
${KICAD10_3DMODEL_DIR}/Capacitor_SMD.3dshapes/NAME.step
Nothing else in the file is touched. A .bak copy is written first.
"""
import re, sys, shutil

path = sys.argv[1]
shutil.copyfile(path, path + '.bak')
text = open(path, encoding='utf-8').read()

changed = 0
# walk footprint by footprint so the library nickname is known
parts = re.split(r'(\n\t\(footprint ")', text)
res = [parts[0]]
for k in range(1, len(parts), 2):
    head, body = parts[k], parts[k + 1]
    lib = body.split(':', 1)[0] if ':' in body.split('"', 1)[0] else None
    if lib:
        def rep(mm):
            global changed
            changed += 1
            return f'(model "${{KICAD10_3DMODEL_DIR}}/{lib}.3dshapes/{mm.group(1)}"'
        body = re.sub(r'\(model "kicad-embed://([^"]+)"', rep, body)
    res += [head, body]
open(path, 'w', encoding='utf-8').write(''.join(res))
print(f'{changed} model links re-pointed; backup at {path}.bak')
