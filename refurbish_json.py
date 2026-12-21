import json
from pathlib import Path

def write_json_nobom(path: Path, data: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")

def build_deferred_jsons(pack_root: Path):
    write_json_nobom(pack_root / "lighting" / "global.json", {
        "format_version": "1.26.0",
        "minecraft:lighting_settings": {
            "description": {"identifier": "mifjpn_pt_refurbish:global_lighting"},
            "directional_lights": {
                "orbital": {
                    "sun": {
                        "illuminance": {
                            "0.0": 112000.0, "0.23": 19500.0, "0.27": 450.0,
                            "0.5": 0.0, "0.73": 450.0, "0.77": 19500.0, "1.0": 112000.0
                        },
                        "color": {
                            "0.0": [255, 248, 238, 255], "0.23": [255, 170, 98, 255],
                            "0.27": [216, 100, 64, 255], "0.5": [22, 32, 56, 255],
                            "0.73": [216, 100, 64, 255], "0.77": [255, 176, 106, 255],
                            "1.0": [255, 248, 238, 255]
                        },
                        "orbital_offset_degrees": 325.0
                    },
                    "moon": {"illuminance": 0.34, "color": [174, 200, 255, 255]}
                },
                "flash": {"illuminance": 20.0, "color": [218, 235, 255, 255]}
            },
            "ambient": {
                "illuminance": {"0.0": 0.25, "0.25": 0.095, "0.5": 0.026, "0.75": 0.095, "1.0": 0.25},
                "color": [144, 185, 255, 255]
            },
            "sky": {"intensity": 1.12},
            "point_lights": {
                "colors": {
                    "minecraft:torch": "#FF8538",
                    "minecraft:soul_torch": "#56D4FF",
                    "minecraft:lantern": "#FF8E42",
                    "minecraft:soul_lantern": "#56D4FF",
                    "minecraft:campfire": "#FF7C2E",
                    "minecraft:soul_campfire": "#52CEFF",
                    "minecraft:glowstone": "#FFBD6B",
                    "minecraft:shroomlight": "#FFA454",
                    "minecraft:sea_lantern": "#B8F2FF",
                    "minecraft:end_rod": "#F2ECFF",
                    "minecraft:lava": "#FF5E1A",
                    "minecraft:redstone_torch": "#FF2E1F"
                }
            }
        }
    })

    write_json_nobom(pack_root / "lighting" / "nether.json", {
        "format_version": "1.26.0",
        "minecraft:lighting_settings": {
            "description": {"identifier": "mifjpn_pt_refurbish:nether_lighting"},
            "ambient": {"illuminance": 0.14, "color": [218, 96, 62, 255]}
        }
    })

    write_json_nobom(pack_root / "lighting" / "the_end.json", {
        "format_version": "1.26.0",
        "minecraft:lighting_settings": {
            "description": {"identifier": "mifjpn_pt_refurbish:end_lighting"},
            "ambient": {"illuminance": 0.11, "color": [158, 128, 210, 255]}
        }
    })

    write_json_nobom(pack_root / "atmospherics" / "atmospherics.json", {
        "format_version": "1.21.40",
        "minecraft:atmosphere_settings": {
            "description": {"identifier": "mifjpn_pt_refurbish:volumetric_convective_atmosphere"},
            "sky_zenith_color": {
                "0.0": [24, 74, 194, 255], "0.24": [36, 60, 132, 255],
                "0.5": [6, 12, 28, 255], "0.76": [36, 60, 132, 255], "1.0": [24, 74, 194, 255]
            },
            "sky_horizon_color": {
                "0.0": [164, 206, 250, 255], "0.24": [250, 146, 90, 255],
                "0.5": [16, 26, 50, 255], "0.76": [250, 152, 96, 255], "1.0": [164, 206, 250, 255]
            },
            "horizon_blend_stops": {"min": -0.05, "start": 0.0, "mie_start": 0.035, "max": 0.40},
            "rayleigh_strength": 1.22,
            "sun_mie_strength": 0.92,
            "moon_mie_strength": 0.36,
            "sun_glare_shape": 9.0
        }
    })

    write_json_nobom(pack_root / "color_grading" / "color_grading.json", {
        "format_version": "1.21.40",
        "minecraft:color_grading_settings": {
            "description": {"identifier": "mifjpn_pt_refurbish:hdr_filmic_grading"},
            "color_grading": {
                "midtones": {"saturation": [1.06, 1.06, 1.06], "contrast": [1.04, 1.04, 1.04], "gamma": [1.00, 1.00, 1.01], "gain": [1.00, 1.00, 1.00]},
                "highlights": {"highlightsMin": 0.56, "saturation": [1.02, 1.02, 1.03], "contrast": [1.03, 1.03, 1.03], "gain": [1.01, 1.01, 1.02]},
                "shadows": {"shadowsMax": 0.22, "saturation": [1.03, 1.04, 1.06], "contrast": [1.02, 1.02, 1.02], "gain": [0.99, 1.00, 1.02]}
            },
            "tone_mapping": {"operator": "hable"}
        }
    })

    write_json_nobom(pack_root / "pbr" / "global.json", {
        "format_version": "1.21.40",
        "minecraft:pbr_fallback_settings": {
            "global": {"default_metalness_emissive_roughness": [0.0, 0.0, 0.80]},
            "actors": {"default_metalness_emissive_roughness": [0.0, 0.0, 0.75]},
            "blocks": {"default_metalness_emissive_roughness": [0.0, 0.0, 0.80]},
            "items": {"default_metalness_emissive_roughness": [0.0, 0.0, 0.70]}
        }
    })

    write_json_nobom(pack_root / "water" / "water.json", {
        "format_version": "1.21.40",
        "minecraft:water_settings": {
            "description": {"identifier": "mifjpn_pt_refurbish:beer_lambert_water"},
            "particle_concentrations": {"cdom": 0.62, "chlorophyll": 0.30, "suspended_sediment": 0.07},
            "waves": {
                "enabled": True, "depth": 0.88, "direction_increment": 28.0,
                "frequency": 1.16, "frequency_scaling": 1.25, "mix": 0.40,
                "octaves": 12, "pull": 0.30, "sampleWidth": 0.22,
                "shape": 1.38, "speed": 1.15, "speed_scaling": 1.07
            },
            "caustics": {"enabled": True, "frame_length": 0.05, "power": 2, "scale": 0.95}
        }
    })

    write_json_nobom(pack_root / "fogs" / "default_fog_setting.json", {
        "format_version": "1.16.100",
        "minecraft:fog_settings": {
            "description": {"identifier": "mifjpn_pt_refurbish:fog_default"},
            "distance": {
                "air": {"fog_start": 0.66, "fog_end": 1.0, "fog_color": "#A4CEFA", "render_distance_type": "render"},
                "water": {"fog_start": 2.0, "fog_end": 46.0, "fog_color": "#268CD9", "render_distance_type": "fixed"},
                "weather": {"fog_start": 0.22, "fog_end": 0.84, "fog_color": "#7388A4", "render_distance_type": "render"}
            },
            "volumetric": {
                "density": {
                    "air": {"max_density": 0.012, "zero_density_height": 1024.0, "max_density_height": 56.0},
                    "water": {"max_density": 0.082, "uniform": True},
                    "weather": {"max_density": 0.042, "uniform": True}
                },
                "media_coefficients": {
                    "air": {"scattering": [0.017, 0.023, 0.038], "absorption": [0.001, 0.001, 0.0005]},
                    "water": {"scattering": [0.015, 0.055, 0.085], "absorption": [0.150, 0.045, 0.015]}
                }
            }
        }
    })

    write_json_nobom(pack_root / "fogs" / "snow_fog_setting.json", {
        "format_version": "1.16.100",
        "minecraft:fog_settings": {
            "description": {"identifier": "mifjpn_pt_refurbish:fog_snow"},
            "distance": {
                "air": {"fog_start": 0.58, "fog_end": 1.0, "fog_color": "#DCEBFA", "render_distance_type": "render"},
                "weather": {"fog_start": 0.28, "fog_end": 0.88, "fog_color": "#CAD8E8", "render_distance_type": "render"}
            },
            "volumetric": {
                "density": {
                    "air": {"max_density": 0.015, "zero_density_height": 1024.0, "max_density_height": 64.0},
                    "weather": {"max_density": 0.036, "uniform": True}
                }
            }
        }
    })

    write_json_nobom(pack_root / "fogs" / "hell_fog_setting.json", {
        "format_version": "1.16.100",
        "minecraft:fog_settings": {
            "description": {"identifier": "mifjpn_pt_refurbish:fog_nether"},
            "distance": {"air": {"fog_start": 0.12, "fog_end": 0.85, "fog_color": "#5C1B12", "render_distance_type": "render"}}
        }
    })

    write_json_nobom(pack_root / "fogs" / "the_end_fog_setting.json", {
        "format_version": "1.16.100",
        "minecraft:fog_settings": {
            "description": {"identifier": "mifjpn_pt_refurbish:fog_the_end"},
            "distance": {"air": {"fog_start": 0.35, "fog_end": 0.96, "fog_color": "#160D26", "render_distance_type": "render"}}
        }
    })

    write_json_nobom(pack_root / "biomes_client.json", {
        "biomes": {
            "default": {
                "water_surface_color": "#268CD9",
                "water_surface_transparency": 0.60,
                "water_fog_color": "#1864A8",
                "water_fog_distance": 46,
                "fog_identifier": "mifjpn_pt_refurbish:fog_default"
            },
            "ice_plains": {"fog_identifier": "mifjpn_pt_refurbish:fog_snow"},
            "snowy_slopes": {"fog_identifier": "mifjpn_pt_refurbish:fog_snow"},
            "frozen_peaks": {"fog_identifier": "mifjpn_pt_refurbish:fog_snow"},
            "cold_taiga": {"fog_identifier": "mifjpn_pt_refurbish:fog_snow"},
            "hell": {"fog_identifier": "mifjpn_pt_refurbish:fog_nether"},
            "nether_wastes": {"fog_identifier": "mifjpn_pt_refurbish:fog_nether"},
            "the_end": {"fog_identifier": "mifjpn_pt_refurbish:fog_the_end"}
        }
    })
