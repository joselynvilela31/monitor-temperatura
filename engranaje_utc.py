import bpy
import math
import bmesh

# Borrar cubo por defecto
if "Cube" in bpy.data.objects:
    bpy.data.objects.remove(bpy.data.objects["Cube"], do_unlink=True)

# Crear base del engranaje
bpy.ops.mesh.primitive_cylinder_add(radius=2.0, depth=0.8, vertices=32, location=(0,0,0))
gear = bpy.context.object
gear.name = "Engranaje_Eje2"

# Crear dientes
num_teeth = 16
tooth_radius_ext = 2.4
tooth_width = 0.35

for i in range(num_teeth):
    angle = (2 * math.pi / num_teeth) * i
    x = math.cos(angle) * 2.0
    y = math.sin(angle) * 2.0
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x, y, 0))
    tooth = bpy.context.object
    tooth.scale = (tooth_width, 0.4, 0.8)
    tooth.rotation_euler = (0, 0, angle)
    bool_mod = gear.modifiers.new(name=f"Tooth_{i}", type="BOOLEAN")
    bool_mod.operation = "UNION"
    bool_mod.object = tooth
    bpy.context.view_layer.objects.active = gear
    bpy.ops.object.modifier_apply(modifier=bool_mod.name)
    bpy.data.objects.remove(tooth, do_unlink=True)

# Agujero del eje central
bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=1.0, vertices=16, location=(0,0,0))
shaft_hole = bpy.context.object
bool_mod = gear.modifiers.new(name="ShaftHole", type="BOOLEAN")
bool_mod.operation = "DIFFERENCE"
bool_mod.object = shaft_hole
bpy.context.view_layer.objects.active = gear
bpy.ops.object.modifier_apply(modifier=bool_mod.name)
bpy.data.objects.remove(shaft_hole, do_unlink=True)

# --- INICIO DE AGREGADOS (CORAZÓN GRABADO Y TEXTO UTC PASANTE) ---

def create_heart_mesh(scale, depth, location):
    """
    Crea un objeto de malla 3D cerrado con forma de corazón usando ecuaciones paramétricas.
    """
    mesh = bpy.data.meshes.new("HeartMesh")
    obj = bpy.data.objects.new("Heart", mesh)
    bpy.context.collection.objects.link(obj)
    
    bm = bmesh.new()
    num_points = 32
    verts_top = []
    verts_bottom = []
    z_top = location[2] + (depth / 2.0)
    z_bottom = location[2] - (depth / 2.0)
    
    for i in range(num_points):
        t = (2 * math.pi / num_points) * i
        x_raw = 16 * (math.sin(t) ** 3)
        y_raw = 13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t)
        x_offset = x_raw * scale
        y_offset = (y_raw + 2.5) * scale
        
        vt = bm.verts.new((x_offset + location[0], y_offset + location[1], z_top))
        verts_top.append(vt)
        vb = bm.verts.new((x_offset + location[0], y_offset + location[1], z_bottom))
        verts_bottom.append(vb)
        
    vt_center = bm.verts.new((location[0], location[1], z_top))
    vb_center = bm.verts.new((location[0], location[1], z_bottom))
    bm.verts.ensure_lookup_table()
    
    for i in range(num_points):
        v1 = verts_top[i]
        v2 = verts_top[(i + 1) % num_points]
        bm.faces.new((vt_center, v1, v2))
        
    for i in range(num_points):
        v1 = verts_bottom[i]
        v2 = verts_bottom[(i + 1) % num_points]
        bm.faces.new((vb_center, v2, v1))
        
    for i in range(num_points):
        vt1 = verts_top[i]
        vt2 = verts_top[(i + 1) % num_points]
        vb1 = verts_bottom[i]
        vb2 = verts_bottom[(i + 1) % num_points]
        bm.faces.new((vt1, vb1, vb2, vt2))
        
    bm.to_mesh(mesh)
    bm.free()
    
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    return obj

# Limpiar restos previos si existen
for obj_name in ["Heart", "Text_UTC"]:
    if obj_name in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects[obj_name], do_unlink=True)

# 1. Grabar la figura del corazón con profundidad (en la cara frontal, Y = -1.1)
heart_cutter = create_heart_mesh(scale=0.035, depth=0.2, location=(0.0, -1.1, 0.4))
bool_mod = gear.modifiers.new(name="HeartCut", type="BOOLEAN")
bool_mod.operation = "DIFFERENCE"
bool_mod.object = heart_cutter
bpy.context.view_layer.objects.active = gear
bpy.ops.object.modifier_apply(modifier=bool_mod.name)
bpy.data.objects.remove(heart_cutter, do_unlink=True)

# 2. Grabar el texto "UTC" de lado a lado (atravesando todo el engranaje)
bpy.ops.object.text_add(location=(0, 0, 0))
text_obj = bpy.context.object
text_obj.name = "Text_UTC"
text_obj.data.body = "UTC"
text_obj.data.size = 0.55
text_obj.data.align_x = 'CENTER'
text_obj.data.align_y = 'CENTER'
text_obj.data.extrude = 0.5  # Grosor total de 1.0 (atraviesa el engranaje de grosor 0.8)
text_obj.location = (0.0, 1.0, 0.0) # Z = 0.0 para centrar el corte pasante

# Convertir a malla
bpy.context.view_layer.objects.active = text_obj
text_obj.select_set(True)
bpy.ops.object.convert(target='MESH')
text_mesh_obj = bpy.context.active_object

# Diferencia booleana
bool_mod = gear.modifiers.new(name="TextCut", type="BOOLEAN")
bool_mod.operation = "DIFFERENCE"
bool_mod.object = text_mesh_obj
bpy.context.view_layer.objects.active = gear
bpy.ops.object.modifier_apply(modifier=bool_mod.name)
bpy.data.objects.remove(text_mesh_obj, do_unlink=True)

# --- FIN DE AGREGADOS ---

print("Engranaje modelado procedimentalmente con exito.")
