"""Blender 5.0: change one control, measure the assembly, restore on exit."""
import bpy
from mathutils import Vector

KEY, START, AXIS, VALUES, LOCKED = ('partition_pos', 3.18, 0, [3.0, 3.01, 3.02, 3.03, 3.04, 3.05, 3.06, 3.07, 3.08, 3.09, 3.1, 3.11, 3.12, 3.13, 3.14, 3.15, 3.16, 3.17, 3.18, 3.19, 3.2, 3.21, 3.22, 3.23, 3.24, 3.25, 3.26, 3.27, 3.28, 3.29, 3.3, 3.31, 3.32, 3.33, 3.34, 3.18], '通风柜2_操作台面')
MOVING = [
    'GF_隔断门拉手',
    'GF_隔断门框L',
    'GF_隔断门框R',
    'GF_隔断门框T',
    'GPT2_玻璃门拉手',
    'GPT2_玻璃门拉手座0',
    'GPT2_玻璃门拉手座1',
    'GPT2_玻璃门框上',
    'GPT2_玻璃门框下',
    'GPT2_隔断横框0',
    'GPT2_隔断横框1',
    'GPT2_隔断横框2',
    'GPT2_隔断横框3',
    'GPT2_隔断竖框0',
    'GPT2_隔断竖框1',
    'GPT2_隔断竖框2',
    'GPT2_隔断竖框3',
    'GPT2_隔断竖框4',
    'GPT2_隔断节点0_0',
    'GPT2_隔断节点0_1',
    'GPT2_隔断节点1_0',
    'GPT2_隔断节点1_1',
    'GPT2_隔断节点2_0',
    'GPT2_隔断节点2_1',
    'ITER_隔断中轨',
    'ITER_隔断底轨',
    'ITER_隔断立柱0',
    'ITER_隔断立柱1',
    'ITER_隔断立柱2',
    'ITER_隔断立柱3',
    'ITER_隔断顶轨',
    'RB_GlassRail',
    '分区隔断玻璃',
    '分区隔断立柱_0',
    '分区隔断立柱_1',
    '分区隔断立柱_2',
    '分区隔断立柱_3',
    '分区隔断顶框',
]
MOVING.append("行程标识")
objects = bpy.context.scene.objects
root = objects.get("Lab_Root")

def report(label, passed):
    print(("PASS " if passed else "FAIL ") + label)
    return passed

def apply(value):
    root[KEY] = float(value)
    root.update_tag()
    bpy.context.view_layer.update()

def positions():
    return {name: objects[name].matrix_world.translation.copy() for name in MOVING}

def test():
    initial = root[KEY]
    try:
        apply(START)
        base = positions()
        locked = objects[LOCKED].matrix_world.copy()
        for value in VALUES:
            apply(value)
            signal = objects['行程标识']
            anchor = signal.constraints.get('贴合工作面')
            if anchor is None or anchor.mute or not signal.active_material:
                return False
            group = next((node for node in signal.active_material.node_tree.nodes if node.type=='GROUP'), None)
            if not group or abs(group.inputs[0].default_value - (value-min(VALUES))/(max(VALUES)-min(VALUES))) > .0001:
                return False
            delta = Vector((0, 0, 0))
            delta[AXIS] = value - START
            if objects[LOCKED].matrix_world != locked:
                return False
            for name, point in positions().items():
                if (point - base[name] - delta).length > 0.0001:
                    return False
        return True
    finally:
        apply(initial)

ready = report("objects", root is not None and all(name in objects for name in MOVING + [LOCKED]))
passed = report("parameters", ready and KEY in root and test())
packed = report("packed-resources", not bpy.utils.blend_paths(packed=False))
if not (ready and passed and packed):
    raise SystemExit(1)
