"""Renders a rigged, animated 3D model as the frames of a monster sprite, for deploy/sprites/build.py to pack.

Run inside Blender, which reads the model:
    blender -b --factory-startup -P deploy/sprites/render.py -- <monster>.json <model folder> <output folder>

The .json names the model file (an FBX with the motions in it) and, for each of the sprite's actions in the order the
client plays them (idle, walk, attack, hurt, die), the motion and the frames of it to draw, optionally leaning the
body back by some degrees on each. It may also give an exposure, in stops, that brightens a dark texture to match
official sprites. Every frame is drawn from five sides, facing south, southwest, west, northwest and north, under a
camera tilted down like the game's; build.py mirrors the west-facing ones for the east.

Writes <output>/<action>/<side>_<frame>.png, drawn SUPERSAMPLE times larger than the sprite, with a transparent
background, and <output>/render.json: how many times larger, and where the model's feet are in each picture.
"""
import json
import math
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

SUPERSAMPLE = 4
CANVAS = 128            # each picture's width and height in sprite pixels
ELEVATION = 35          # how far the camera looks down, in degrees
# Which way the model is turned to face each side; it faces the camera (south) unturned.
SIDES = {'S': 0, 'SW': -45, 'W': -90, 'NW': -135, 'N': 180}


def stage(model_height, height, exposure):
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.eevee.taa_render_samples = 16
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = CANVAS * SUPERSAMPLE
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.exposure = exposure

    world = bpy.data.worlds.new('World')
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs[1].default_value = 2.6
    scene.world = world
    # From above, in front and to the left, as official sprites are lit.
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
    sun.data.energy = 3.2
    sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
    scene.collection.objects.link(sun)

    camera = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = CANVAS * model_height / height
    tilt = math.radians(ELEVATION)
    camera.location = (0, -10 * math.cos(tilt), model_height * 0.4 + 10 * math.sin(tilt))
    camera.rotation_euler = (math.radians(90) - tilt, 0, 0)
    scene.collection.objects.link(camera)
    scene.camera = camera
    return scene, camera


def main(definition, model_folder, out):
    monster = json.loads(open(definition, encoding='utf-8').read())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(model_folder, monster['model']))
    armature = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    motions = {action.name.split('|')[1]: action for action in bpy.data.actions}
    # Turning and leaning happen on a pivot at the feet, after the importer's own rotation of the armature.
    pivot = bpy.data.objects.new('Pivot', None)
    bpy.context.scene.collection.objects.link(pivot)
    armature.parent = pivot

    # The model's height standing in the first frame drawn, which the .json's height in pixels scales to. That's its
    # upright height: the camera's tilt shortens it on screen, by about a fifth at 35 degrees.
    first = monster['actions'][0]
    armature.animation_data.action = motions[first['motion']]
    bpy.context.scene.frame_set(first['frames'][0])
    depsgraph = bpy.context.evaluated_depsgraph_get()
    model_height = max((mesh.evaluated_get(depsgraph).matrix_world @ v.co).z
                       for mesh in meshes for v in mesh.evaluated_get(depsgraph).data.vertices)
    scene, camera = stage(model_height, monster['height'], monster.get('exposure', 0))
    bpy.context.view_layer.update()     # places the new camera, which the projection reads
    u, v, _ = world_to_camera_view(scene, camera, Vector((0, 0, 0)))
    size = CANVAS * SUPERSAMPLE

    for action in monster['actions']:
        armature.animation_data.action = motions[action['motion']]
        leans = action.get('lean', [0] * len(action['frames']))
        for side, turn in SIDES.items():
            for index, (frame, lean) in enumerate(zip(action['frames'], leans, strict=True)):
                pivot.rotation_euler = (-math.radians(lean), 0, math.radians(turn))
                scene.frame_set(frame)
                scene.render.filepath = os.path.join(out, action['name'], f'{side}_{index:02d}.png')
                bpy.ops.render.render(write_still=True)

    with open(os.path.join(out, 'render.json'), 'w') as file:
        json.dump({'supersample': SUPERSAMPLE, 'feet': [u * size, (1 - v) * size]}, file)


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
