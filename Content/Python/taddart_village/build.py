"""Builds /Game/Taddart/Maps/L_Village inside Unreal Editor from layout.py.

Never overwrites an existing level. The outcome goes to Saved/Taddart/build_village.json.
"""
import json
import os
import traceback

import unreal

from . import layout

MAP = "/Game/Taddart/Maps/L_Village"
MATERIALS = "/Game/Taddart/Materials"
# dark colour, light colour, roughness
PALETTE = {
    "PiseOchre": ((0.30, 0.17, 0.085), (0.42, 0.26, 0.14), 0.95),
    "PiseRed": ((0.27, 0.11, 0.06), (0.38, 0.18, 0.10), 0.95),
    "PisePale": ((0.38, 0.27, 0.17), (0.50, 0.38, 0.25), 0.95),
    "Ground": ((0.20, 0.13, 0.08), (0.32, 0.22, 0.14), 1.0),
    "Stone": ((0.15, 0.13, 0.11), (0.28, 0.25, 0.21), 0.9),
    "Wood": ((0.07, 0.04, 0.02), (0.13, 0.08, 0.045), 0.8),
    "Crops": ((0.05, 0.09, 0.02), (0.11, 0.17, 0.05), 1.0),
}
warnings = []


def optional(obj, **props):
    """Cosmetic settings: a renamed property is reported, not fatal."""
    for name, value in props.items():
        try:
            obj.set_editor_property(name, value)
        except Exception as error:
            warnings.append(f"{type(obj).__name__}.{name}: {error}")


def require(value, what):
    if not value:
        raise RuntimeError(what)
    return value


def make_materials():
    lib, assets = unreal.MaterialEditingLibrary, unreal.EditorAssetLibrary
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    path = f"{MATERIALS}/M_Taddart_Blockout"
    if assets.does_asset_exist(path):
        master = assets.load_asset(path)
    else:
        master = require(tools.create_asset("M_Taddart_Blockout", MATERIALS, unreal.Material,
                                            unreal.MaterialFactoryNew()), "cannot create the master material")

        def node(cls, x, y, **props):
            expression = lib.create_material_expression(master, cls, x, y)
            for key, value in props.items():
                expression.set_editor_property(key, value)
            return expression

        dark = node(unreal.MaterialExpressionVectorParameter, -700, -200, parameter_name="Dark")
        light = node(unreal.MaterialExpressionVectorParameter, -700, 50, parameter_name="Light")
        rough = node(unreal.MaterialExpressionScalarParameter, -400, 300, parameter_name="Roughness", default_value=0.95)
        # With no Position input, Noise samples the absolute world position: no tiling on scaled cubes.
        noise = node(unreal.MaterialExpressionNoise, -700, 300, scale=0.01, levels=5, output_min=0.0, output_max=1.0)
        lerp = node(unreal.MaterialExpressionLinearInterpolate, -350, 0)
        for source, pin in ((dark, "A"), (light, "B"), (noise, "Alpha")):
            require(lib.connect_material_expressions(source, "", lerp, pin), f"material pin {pin}")
        require(lib.connect_material_property(lerp, "", unreal.MaterialProperty.MP_BASE_COLOR), "base colour pin")
        require(lib.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS), "roughness pin")
        lib.recompile_material(master)
        require(assets.save_loaded_asset(master), "cannot save the master material")

    out = {}
    for name, (dark_rgb, light_rgb, roughness) in PALETTE.items():
        path = f"{MATERIALS}/MI_{name}"
        if assets.does_asset_exist(path):
            out[name] = assets.load_asset(path)
            continue
        instance = require(tools.create_asset(f"MI_{name}", MATERIALS, unreal.MaterialInstanceConstant,
                                              unreal.MaterialInstanceConstantFactoryNew()), f"cannot create {path}")
        lib.set_material_instance_parent(instance, master)
        lib.set_material_instance_vector_parameter_value(instance, "Dark", unreal.LinearColor(*dark_rgb, 1.0))
        lib.set_material_instance_vector_parameter_value(instance, "Light", unreal.LinearColor(*light_rgb, 1.0))
        lib.set_material_instance_scalar_parameter_value(instance, "Roughness", roughness)
        lib.update_material_instance(instance)
        require(assets.save_loaded_asset(instance), f"cannot save {path}")
        out[name] = instance
    return out


def find_game_mode():
    for path in unreal.EditorAssetLibrary.list_assets("/Game/ThirdPerson", recursive=True):
        if path.endswith(".BP_ThirdPersonGameMode"):
            return unreal.EditorAssetLibrary.load_blueprint_class(path.split(".")[0])
    raise RuntimeError("BP_ThirdPersonGameMode not found: run Tools/Setup-Taddart.ps1 to copy Epic's template")


def build():
    unreal.AssetRegistryHelpers.get_asset_registry().wait_for_completion()
    if unreal.EditorAssetLibrary.does_asset_exist(MAP):
        raise RuntimeError(f"{MAP} already exists; nothing was changed")
    game_mode = require(find_game_mode(), "cannot load BP_ThirdPersonGameMode")
    materials = make_materials()
    cube = require(unreal.load_asset("/Engine/BasicShapes/Cube"), "engine cube")
    cone = require(unreal.load_asset("/Engine/BasicShapes/Cone"), "engine cone")

    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    require(levels.new_level(MAP), f"cannot create {MAP}")

    def spawn(cls, label, folder, location=(0, 0, 0), rotation=None):
        actor = require(actors.spawn_actor_from_class(cls, unreal.Vector(*location), rotation or unreal.Rotator()),
                        f"cannot spawn {label}")
        actor.set_actor_label(label)
        actor.set_folder_path(folder)
        return actor

    def spawn_mesh(mesh, label, folder, location, scale, material):
        actor = spawn(unreal.StaticMeshActor, label, folder, location)
        component = actor.static_mesh_component
        component.set_static_mesh(mesh)
        component.set_material(0, materials[material])
        actor.set_actor_scale3d(unreal.Vector(*scale))

    boxes, peaks = layout.boxes(), layout.peaks()
    with unreal.ScopedSlowTask(len(boxes), "TADDART: village") as task:
        for box in boxes:
            task.enter_progress_frame(1)
            spawn_mesh(cube, box.name, box.folder, box.center, [s / 100 for s in box.size], box.material)
    for peak in peaks:
        x, y, z = peak.base
        spawn_mesh(cone, peak.name, "Terrain/Peaks", (x, y, z + peak.height / 2),
                   (peak.diameter / 100, peak.diameter / 100, peak.height / 100), "Stone")

    sun = spawn(unreal.DirectionalLight, "Sun", "Lighting", (0, 0, 3000), unreal.Rotator(roll=0, pitch=-24, yaw=55))
    light = sun.get_component_by_class(unreal.DirectionalLightComponent)
    light.set_mobility(unreal.ComponentMobility.MOVABLE)
    optional(light, atmosphere_sun_light=True, intensity=10.0, light_source_angle=0.54)
    spawn(unreal.SkyAtmosphere, "SkyAtmosphere", "Lighting")
    spawn(unreal.VolumetricCloud, "Clouds", "Lighting")
    sky = spawn(unreal.SkyLight, "SkyLight", "Lighting").get_component_by_class(unreal.SkyLightComponent)
    sky.set_mobility(unreal.ComponentMobility.MOVABLE)
    optional(sky, real_time_capture=True)
    fog = spawn(unreal.ExponentialHeightFog, "Fog", "Lighting")
    optional(fog.get_component_by_class(unreal.ExponentialHeightFogComponent), fog_density=0.008)
    volume = spawn(unreal.PostProcessVolume, "GlobalPostProcess", "Lighting")
    volume.set_editor_property("unbound", True)
    settings = volume.get_editor_property("settings")
    optional(settings, override_lumen_final_gather_quality=True, lumen_final_gather_quality=2.0,
             override_lumen_reflection_quality=True, lumen_reflection_quality=2.0)
    volume.set_editor_property("settings", settings)

    spawn(unreal.PlayerStart, "PlayerStart", "Gameplay", layout.player_start())
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    world.get_world_settings().set_editor_property("default_game_mode", game_mode)
    require(levels.save_current_level(), "cannot save the level")
    return {"map": MAP, "boxes": len(boxes), "peaks": len(peaks)}


def main():
    result = {"ok": False}
    try:
        result.update(build(), ok=True)
    except Exception as error:
        result.update(error=str(error), traceback=traceback.format_exc())
        unreal.log_error(f"TADDART: {error}")
    result["warnings"] = warnings
    folder = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "Taddart")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "build_village.json"), "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
    unreal.log(f"TADDART: {json.dumps(result)}")
    return result
