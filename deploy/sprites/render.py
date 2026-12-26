"""Renders a 3D model as the frames of a monster sprite, for deploy/sprites/build.py to pack.

Run inside Blender, which reads the model:
    blender -b --factory-startup -P deploy/sprites/render.py -- <monster>.json <model folder> <output folder>

The .json names the model file, its color texture, and the sprite's actions in the order the client plays them (idle,
walk, attack, hurt, die). The model file is an FBX, or a .blend one was imported into and corrected in: a file with
nothing else in it, as everything in it is drawn, and with the motions' imported names. An action of a rigged model names
a motion in the model file and the frames of it to draw, or names none to draw the model in the pose it was made in, as a
model with no armature is drawn (below). With a motion, hold may list bones to keep in the pose the model was made in,
such as an arm carrying a tray or legs the motion bends. List every bone of the limb: one below a held bone still moves
unless it's listed too.
Each action may also move the whole body, frame by frame, with lists as long as its frames: lean (degrees back), roll
(degrees onto its left side), stretch (its height, as a share of its own; the width eases in or out to keep the volume),
lift (up) and reach (forward), these two as shares of the model's height, spin (degrees it turns about its own upright
line, before it leans or rolls) and flap (degrees the wings swing back). A winged model's .json gives a wing_hinge for
flap: how far from its middle, as a share of its width, the wings start; the parts beyond it on either side, in the back
half of the model, where wings grow, swing about upright lines there. Legs and antennae, in front of the middle or
beside it, stay put. A model with no armature has no motions: each of its
actions draws the model as it was made, one picture for each entry of those lists, which is how a slime, a flyer or
another body with no limbs is animated. The .json may also give an exposure, in stops, that brightens a dark texture to
match official sprites, and a shine for a glossy body such as a slime's: how bright a small band facing the light is, a
highlight like official slimes have. Every frame is drawn from five sides, facing south, southwest, west, northwest and
north, under a camera tilted down like the game's; build.py mirrors the west-facing ones for the east.

The model is drawn in the flat colors of the texture deploy/sprites/flatten.py made, shaded in a few hard bands of
light from one side (toon shading) rather than lit smoothly, as hand-drawn sprites are: cool, dark shadows and warm
light, as official sprites have, with folds and creases darkened where the body hides them from the light. Thin, faint
dark lines mark where one part overlaps another or the surface folds sharply, such as a snout, a leg or a leaf, as
official sprites' details are.

Writes <output>/<action>/<side>_<frame>.png, drawn SUPERSAMPLE times larger than the sprite, with a transparent
background, and <output>/render.json: how many times larger, and where the model's feet are in each picture.
"""
import json
import math
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Matrix, Vector

SUPERSAMPLE = 4
CANVAS = 4              # each picture's width and height, as a multiple of the monster's height: room for a death that
                        # falls flat, or is thrown up and over
ELEVATION = 35          # how far the camera looks down, in degrees
# Which way the model is turned to face each side; it faces the camera (south) unturned.
SIDES = {'S': 0, 'SW': -45, 'W': -90, 'NW': -135, 'N': 180}
# Toward the light: from above, in front and to the left, as official sprites are lit. It stays put as the model
# turns, so every side is lit from the same corner of the screen.
LIGHT = Vector((-0.55, -0.65, 0.75)).normalized()
# The bands of light, from the shadowed side to the lit one: where each starts, from 0 (facing away from the light)
# to 1 (facing it), and what it multiplies the texture's red, green and blue by: bluish in the shade, warm in the light.
BANDS = [(0.0, (0.24, 0.3, 0.5)), (0.22, (0.42, 0.48, 0.66)), (0.36, (0.6, 0.66, 0.8)), (0.48, (0.8, 0.84, 0.92)),
         (0.6, (0.96, 0.97, 0.98)), (0.72, (1.1, 1.08, 1.02)), (0.88, (1.3, 1.26, 1.12))]
SHINE = 0.95            # where a glossy body's shine starts, on the same scale
CREASE = 0.2            # how far a fold or crease shades the surface around it, as a share of the model's height
# The detail lines: their color, how opaque they are, how wide in rendered pixels (one sprite pixel at SUPERSAMPLE),
# and the widest angle, in degrees, between two faces that still counts as a fold and gets a line.
LINE_COLOR = (0.16, 0.1, 0.1)
LINE_ALPHA = 0.45
LINE_WIDTH = SUPERSAMPLE
LINE_FOLD = 140
WING_EASE = 0.05        # how far past the hinge, as a share of the model's width or depth, a wing eases into its swing


def toon(material, texture, levels, crease):
    """Makes the material show the texture lit in levels, bands like BANDS, by how much each surface faces LIGHT and how
    open it is (ambient occlusion within crease, a distance), with no other light."""
    nodes, links = material.node_tree.nodes, material.node_tree.links
    output = next(node for node in nodes if node.type == 'OUTPUT_MATERIAL')
    image = nodes.new('ShaderNodeTexImage')
    image.image = texture
    facing = nodes.new('ShaderNodeVectorMath')
    facing.operation = 'DOT_PRODUCT'
    facing.inputs[1].default_value = LIGHT
    links.new(nodes.new('ShaderNodeNewGeometry').outputs['Normal'], facing.inputs[0])
    halved = nodes.new('ShaderNodeMath')            # from -1..1 to 0..1
    halved.operation = 'MULTIPLY_ADD'
    halved.inputs[1].default_value = halved.inputs[2].default_value = 0.5
    links.new(facing.outputs['Value'], halved.inputs[0])
    occlusion = nodes.new('ShaderNodeAmbientOcclusion')
    occlusion.inputs['Distance'].default_value = crease
    shaded = nodes.new('ShaderNodeMath')
    shaded.operation = 'MULTIPLY'
    links.new(halved.outputs['Value'], shaded.inputs[0])
    links.new(occlusion.outputs['AO'], shaded.inputs[1])
    bands = nodes.new('ShaderNodeValToRGB')
    bands.color_ramp.interpolation = 'CONSTANT'
    # The ramp starts with two elements; the ones added in between take their place in order of position.
    elements = bands.color_ramp.elements
    elements[0].position, elements[-1].position = levels[0][0], levels[-1][0]
    for start, _color in levels[1:-1]:
        elements.new(start)
    for element, (_start, color) in zip(elements, levels, strict=True):
        element.color = (*color, 1)
    links.new(shaded.outputs['Value'], bands.inputs['Fac'])
    lit = nodes.new('ShaderNodeMix')
    lit.data_type = 'RGBA'
    lit.blend_type = 'MULTIPLY'
    lit.inputs['Factor'].default_value = 1
    links.new(image.outputs['Color'], lit.inputs['A'])
    links.new(bands.outputs['Color'], lit.inputs['B'])
    emission = nodes.new('ShaderNodeEmission')
    links.new(lit.outputs['Result'], emission.inputs['Color'])
    links.new(emission.outputs['Emission'], output.inputs['Surface'])


def stage(model_height, height, exposure):
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.eevee.taa_render_samples = 16
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = CANVAS * height * SUPERSAMPLE
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.exposure = exposure

    camera = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = CANVAS * model_height
    tilt = math.radians(ELEVATION)
    camera.location = (0, -10 * math.cos(tilt), model_height * 0.4 + 10 * math.sin(tilt))
    camera.rotation_euler = (math.radians(90) - tilt, 0, 0)
    scene.collection.objects.link(camera)
    scene.camera = camera

    scene.render.use_freestyle = True
    scene.render.line_thickness_mode = 'ABSOLUTE'
    lines = bpy.context.view_layer.freestyle_settings
    lines.crease_angle = math.radians(LINE_FOLD)
    lineset = lines.linesets[0] if lines.linesets else lines.linesets.new('Lines')
    lineset.select_silhouette = lineset.select_border = lineset.select_crease = lineset.select_contour = True
    lineset.linestyle = lineset.linestyle or bpy.data.linestyles.new('Lines')
    lineset.linestyle.color = LINE_COLOR
    lineset.linestyle.alpha = LINE_ALPHA
    lineset.linestyle.thickness = LINE_WIDTH
    return scene, camera


def wings(meshes, hinge_share):
    """What flap needs to swing a model's wings: each mesh with its vertices' rest positions, the hinge's distance from
    the middle, where the back half starts, the hinge's place front to back (the wings' mean), and the distances across
    and front to back over which a wing eases into its swing, in the model's own space."""
    rest = [(mesh, mesh.matrix_world.copy(), [mesh.matrix_world @ v.co for v in mesh.data.vertices]) for mesh in meshes]
    positions = [position for _mesh, _matrix, positions in rest for position in positions]
    width = max(p.x for p in positions) - min(p.x for p in positions)
    depth = max(p.y for p in positions) - min(p.y for p in positions)
    hinge = hinge_share * width
    back = (max(p.y for p in positions) + min(p.y for p in positions)) / 2      # back is away from the camera, +y
    wing = [p.y for p in positions if abs(p.x) > hinge and p.y > back]
    if not wing:
        raise ValueError(f'nothing lies beyond a wing_hinge of {hinge_share} in the back half: give a smaller one')
    return rest, hinge, back, sum(wing) / len(wing), WING_EASE * width, WING_EASE * depth


def eased(share):
    """0 up to 0, 1 from 1, and a smooth curve between."""
    share = min(max(share, 0), 1)
    return share * share * (3 - 2 * share)


def flap(wing_rest, degrees):
    """Swings the parts of the model beyond the hinge on either side, in its back half, back by degrees, about upright
    lines through the hinge, as wings beat. Near the hinge and the middle they swing less, so a wing bends into the body
    rather than tearing from it."""
    rest, hinge, back, hinge_y, ease_across, ease_back = wing_rest
    for mesh, matrix, positions in rest:
        inverse = matrix.inverted()
        for vertex, position in zip(mesh.data.vertices, positions, strict=True):
            side = math.copysign(1, position.x)
            out = abs(position.x) - hinge
            # Each side turns its own way to swing back.
            angle = (side * math.radians(degrees) * eased(out / ease_across)
                     * eased((position.y - back) / ease_back))
            dx, dy = side * out, position.y - hinge_y
            swung = Vector((side * hinge + dx * math.cos(angle) - dy * math.sin(angle),
                            hinge_y + dx * math.sin(angle) + dy * math.cos(angle), position.z))
            vertex.co = inverse @ swung
        mesh.data.update()


def poses(action):
    """Each picture of the action: its motion frame (None without a motion), lean, roll, stretch, lift, reach, spin and
    flap."""
    moves = {'lean': 0, 'roll': 0, 'stretch': 1, 'lift': 0, 'reach': 0, 'spin': 0, 'flap': 0}
    count = len(action['frames'] if 'motion' in action else next(action[move] for move in moves if move in action))
    columns = [action.get(move, [still] * count) for move, still in moves.items()]
    return list(zip(action['frames'] if 'motion' in action else [None] * count, *columns, strict=True))


def pose(armature, motions, action):
    """Sets a rigged model to play the action's motion, all but the bones it holds, or to stand in its rest pose, the
    one it was made in, for an action with none."""
    if armature:
        armature.data.pose_position = 'POSE' if 'motion' in action else 'REST'
        if 'motion' in action:
            motion = armature.animation_data.action = motions[action['motion']]
            held = [armature.pose.bones[name] for name in action.get('hold', [])]
            for curve in motion.layers[0].strips[0].channelbags[0].fcurves:
                curve.mute = any(curve.data_path.startswith(bone.path_from_id() + '.') for bone in held)
            for bone in held:
                bone.matrix_basis = Matrix()


def main(definition, model_folder, out):
    monster = json.loads(open(definition, encoding='utf-8').read())
    path = os.path.join(model_folder, monster['model'])
    if path.endswith('.blend'):
        bpy.ops.wm.open_mainfile(filepath=path)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=path)
    armature = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
    if not armature and any('motion' in action for action in monster['actions']):
        raise ValueError('only a rigged model has motions: this model has no armature, so it would stand still')
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    motions = {action.name.split('|')[1]: action for action in bpy.data.actions}
    # Turning, leaning and the other moves happen on a pivot at the feet, after the importer's own rotation.
    roots = [o for o in bpy.data.objects if o.parent is None]
    pivot = bpy.data.objects.new('Pivot', None)
    for model in roots:
        model.parent = pivot
    bpy.context.scene.collection.objects.link(pivot)

    # The model's height standing in the first frame drawn, which the .json's height in pixels scales to. That's its
    # upright height: the camera's tilt shortens it on screen, by about a fifth at 35 degrees. The model is stood on
    # the ground there, as many models, rigged ones too, are centered on their origin.
    first = monster['actions'][0]
    pose(armature, motions, first)
    if 'motion' in first:
        bpy.context.scene.frame_set(first['frames'][0])
    depsgraph = bpy.context.evaluated_depsgraph_get()
    heights = [(mesh.evaluated_get(depsgraph).matrix_world @ v.co).z
               for mesh in meshes for v in mesh.evaluated_get(depsgraph).data.vertices]
    model_height = max(heights) - min(heights)
    for model in roots:
        model.delta_location.z -= min(heights)     # which a rigged model's motions, setting its location, leave alone
    scene, camera = stage(model_height, monster['height'], monster.get('exposure', 0))
    flat = bpy.data.images.load(os.path.join(model_folder, os.path.splitext(monster['texture'])[0] + '_flat.png'))
    for material in bpy.data.materials:
        shine = [(SHINE, (monster['shine'],) * 3)] if 'shine' in monster else []
        toon(material, flat, BANDS + shine, CREASE * model_height)
    bpy.context.view_layer.update()     # places the new camera, which the projection reads
    u, v, _ = world_to_camera_view(scene, camera, Vector((0, 0, 0)))
    size = scene.render.resolution_x
    if any('flap' in action for action in monster['actions']) and 'wing_hinge' not in monster:
        raise ValueError('a .json whose actions flap needs a wing_hinge: without one the wings stay still')
    wing_rest = wings(meshes, monster['wing_hinge']) if 'wing_hinge' in monster else None

    for action in monster['actions']:
        pose(armature, motions, action)
        for side, turn in SIDES.items():
            facing = math.radians(turn)
            for index, (frame, lean, roll, stretch, lift, reach, spin, wingbeat) in enumerate(poses(action)):
                tilted = Euler((-math.radians(lean), math.radians(roll), facing)).to_matrix()
                pivot.rotation_euler = (tilted @ Matrix.Rotation(math.radians(spin), 3, 'Z')).to_euler()
                pivot.scale = (1 / math.sqrt(stretch), 1 / math.sqrt(stretch), stretch)
                # Forward is toward the camera (-y) turned by the side's angle.
                pivot.location = (reach * model_height * math.sin(facing), -reach * model_height * math.cos(facing),
                                  lift * model_height)
                if frame is not None:
                    scene.frame_set(frame)
                if wing_rest:
                    flap(wing_rest, wingbeat)
                scene.render.filepath = os.path.join(out, action['name'], f'{side}_{index:02d}.png')
                bpy.ops.render.render(write_still=True)

    with open(os.path.join(out, 'render.json'), 'w') as file:
        json.dump({'supersample': SUPERSAMPLE, 'feet': [u * size, (1 - v) * size]}, file)


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
