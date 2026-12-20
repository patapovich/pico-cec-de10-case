"""Write coloured assembly models (GLB) of turn_case for pictures: render.py OUTDIR"""
import json, struct, sys
import numpy as np
import turn_case as s

def glb(parts, path):
    buf = b''; views = []; acc = []; meshes = []; mats = []; nodes = []
    for i, (p, col, metal) in enumerate(parts):
        k = p.to_mesh()
        v = np.asarray(k.vert_properties)[:, :3][np.asarray(k.tri_verts)].astype('<f4')
        n = np.cross(v[:, 1]-v[:, 0], v[:, 2]-v[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]+1e-12
        n = np.repeat(n[:, None], 3, 1).astype('<f4')
        for q in (v.reshape(-1, 3), n.reshape(-1, 3)):
            views.append({'buffer': 0, 'byteOffset': len(buf), 'byteLength': q.nbytes})
            acc.append({'bufferView': len(views)-1, 'componentType': 5126, 'count': len(q), 'type': 'VEC3',
                        'min': q.min(0).tolist(), 'max': q.max(0).tolist()})
            buf += q.tobytes()
        mats.append({'pbrMetallicRoughness': {'baseColorFactor': [*col, 1], 'metallicFactor': metal, 'roughnessFactor': .6}})
        meshes.append({'primitives': [{'attributes': {'POSITION': 2*i, 'NORMAL': 2*i+1}, 'material': i}]})
        nodes.append({'mesh': i})
    j = json.dumps({'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': list(range(len(nodes)))}], 'nodes': nodes,
                    'meshes': meshes, 'materials': mats, 'accessors': acc, 'bufferViews': views,
                    'buffers': [{'byteLength': len(buf)}]}).encode()
    j += b' '*(-len(j) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 28+len(j)+len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j
                + struct.pack('<II', len(buf), 0x004E4942) + buf)

b, l, a, x = s.base(), s.lid(), s.mock_adapter(), s.mock_xiao()
brd = s.box(-14.1, 14.1, -10.3, 19.3, s.PCB_BOT-.01, s.PCB_TOP+.01)
xb = s.box(-8, 14.5, -12, 14, s.X_BOT-.01, s.X_TOP+.01)
D, L = (.10, .11, .13), (.16, .18, .21); G, M, K = (.02, .30, .16), (.75, .72, .62), (.03, .03, .05)
plug = (s.cyl(0, 0, 0, 12, 4.6) + s.cyl(0, 0, 12, 30, 4.6, 2.4) + s.cyl(0, 0, 30, 46, 2.0)).rotate((90, 0, 0)).translate((s.PLUG_X, 21, s.PLUG_Z))
def scene(dz, dx=0, dp=0):
    return [(b, L, 0), (l.translate((0, 0, dz)), D if not dz else (.30, .34, .40), 0),
            ((a ^ brd).translate((0, 0, dp)), G, 0), ((a - brd).translate((0, 0, dp)), M, .5),
            ((x ^ xb).translate((0, 0, dx)), K, 0), ((x - xb).translate((0, 0, dx)), M, .5)]
o = sys.argv[1]
C = [(p, (.85, .45, .10) if i < 2 else c, m) for i, (p, c, m) in enumerate(scene(0))]
cab = [((s.box(-11, 11, -62, -22.3, s.HDMI_Z-6, s.HDMI_Z+6)), (.10, .10, .11), 0),
       ((s.box(16.6, 43, s.CY-6.25, s.CY+6.25, s.USB_Z-3.5, s.USB_Z+3.5)), (.75, .76, .78), 0)]
glb(C + [(plug, (.06, .06, .06), 0)], o+'/closed.glb')
glb(C + [(plug, (.06, .06, .06), 0)] + cab, o+'/plugs.glb')
E2 = [(p, (.85, .45, .10) if i < 2 else c, m) for i, (p, c, m) in enumerate(scene(34, 18, 8))]
glb(E2, o+'/exploded.glb')
