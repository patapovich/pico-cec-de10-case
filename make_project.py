"""Build NAME-A1mini.3mf: case + ready settings for Bambu A1 mini 0.4 and Copymaster PLA Matte.

Flattens Bambu Studio's own system presets, applies the overrides below and
lets Bambu Studio's command line write and slice the project.
"""
import json, subprocess, pathlib, sys
NAME = sys.argv[1] if len(sys.argv) > 1 else 'cec-turn'
H = pathlib.Path.home()
SYS = H/'.var/app/com.bambulab.BambuStudio/config/BambuStudio/system/BBL'
OUT = pathlib.Path(__file__).resolve().parent
TMP = OUT/'presets'
TMP.mkdir(exist_ok=True)


def flat(kind, name):
    idx = {p.stem: p for p in (SYS/kind).rglob('*.json')}
    d = json.loads(idx[name].read_text())
    r = flat(kind, d['inherits']) if d.get('inherits') else {}
    for inc in d.get('include', []):
        r.update({k: v for k, v in flat(kind, inc).items() if k not in ('name', 'type', 'from', 'instantiation')})
    r.update(d)
    r.pop('include', None)
    return r


def save(kind, name, over, new=None):
    d = flat(kind, name)
    for k in over:
        if k not in d:
            print('note: not in preset chain:', k)
    d.update(over)
    d['inherits'] = name if new else ''
    d['from'] = 'User' if new else 'system'
    if new:
        d['name'] = new
        d[{'process': 'print_settings_id', 'filament': 'filament_settings_id'}[kind]] = [new] if kind == 'filament' else new
    p = TMP/f'{kind}.json'
    p.write_text(json.dumps(d, indent=1))
    return str(p)


m = save('machine', 'Bambu Lab A1 mini 0.4 nozzle', {})
p = save('process', '0.20mm Standard @BBL A1M', {
    'wall_loops': '3', 'sparse_infill_density': '15%', 'enable_support': '0',
    'wall_generator': 'arachne', 'seam_position': 'back', 'brim_type': 'no_brim',
    'outer_wall_speed': ['100'], 'inner_wall_speed': ['150'],
    'curr_bed_type': 'Textured PEI Plate'}, 'CEC-kotelo 0.20mm A1M')
f = save('filament', 'Overture Matte PLA @BBL A1M', {
    'filament_vendor': ['Copymaster3D'],
    'nozzle_temperature_initial_layer': ['220'], 'nozzle_temperature': ['215'],
    'nozzle_temperature_range_low': ['200'], 'nozzle_temperature_range_high': ['230'],
    'textured_plate_temp': ['60'], 'textured_plate_temp_initial_layer': ['60'],
    'filament_max_volumetric_speed': ['12'], 'slow_down_layer_time': ['10']}, 'Copymaster PLA Matte @A1M')
cmd = ['flatpak', 'run', 'com.bambulab.BambuStudio', '--debug', '2', '--load-settings', f'{m};{p}',
       '--load-filaments', f, '--curr-bed-type', 'Textured PEI Plate', '--arrange', '1', '--ensure-on-bed',
       '--slice', '0', '--outputdir', str(OUT), '--export-3mf', f'{NAME}-A1mini.3mf', str(OUT/f'{NAME}.3mf')]
r = subprocess.run(cmd, capture_output=True, text=True, timeout=100)
print('exit', r.returncode, '\n'.join((r.stdout+r.stderr).splitlines()[-15:]))
