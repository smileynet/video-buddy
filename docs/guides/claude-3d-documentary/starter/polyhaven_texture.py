"""Blender: download a CC0 Poly Haven texture set and apply it to a plane.

Run: blender -b -P polyhaven_texture.py -- red_brick_03 out/brick.png
"""

import json
import pathlib
import sys
import urllib.request

import bpy

asset, out = sys.argv[sys.argv.index("--") + 1 :][:2]
cache = pathlib.Path("textures") / asset
cache.mkdir(parents=True, exist_ok=True)


def fetch(url, dest):
    if not dest.exists():
        req = urllib.request.Request(
            url, headers={"User-Agent": "blender-texture-script"}
        )
        dest.write_bytes(urllib.request.urlopen(req).read())
    return dest


req = urllib.request.Request(
    f"https://api.polyhaven.com/files/{asset}",
    headers={"User-Agent": "blender-texture-script"},
)
files = json.load(urllib.request.urlopen(req))
maps = {}
for key in ("Diffuse", "nor_gl", "Rough"):
    url = files[key]["1k"]["jpg"]["url"]
    maps[key] = fetch(url, cache / url.rsplit("/", 1)[1])

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.mesh.primitive_plane_add(size=4)
plane = bpy.context.object
mat = bpy.data.materials.new(asset)
mat.use_nodes = True
nodes, links = mat.node_tree.nodes, mat.node_tree.links
bsdf = nodes["Principled BSDF"]


def image(key, non_color=False):
    node = nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(str(maps[key].resolve()))
    if non_color:
        node.image.colorspace_settings.name = "Non-Color"
    return node


links.new(image("Diffuse").outputs["Color"], bsdf.inputs["Base Color"])
links.new(image("Rough", True).outputs["Color"], bsdf.inputs["Roughness"])
normal = nodes.new("ShaderNodeNormalMap")
links.new(image("nor_gl", True).outputs["Color"], normal.inputs["Color"])
links.new(normal.outputs["Normal"], bsdf.inputs["Normal"])
plane.data.materials.append(mat)

bpy.ops.object.light_add(type="SUN", rotation=(0.9, 0.2, 0.6))
bpy.context.object.data.energy = 3
bpy.ops.object.camera_add(location=(0, -4.2, 2.6), rotation=(1.05, 0, 0))
scene.camera = bpy.context.object
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x, scene.render.resolution_y = 960, 540
scene.render.filepath = str(pathlib.Path(out).resolve())
bpy.ops.render.render(write_still=True)
