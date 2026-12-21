import uuid
import time
import shutil
import zipfile
from pathlib import Path

from refurbish_textures import (
    build_cubemap, build_seamless_clouds_png,
    build_sun_moon_end_sky, build_pack_icon,
)
from refurbish_json import write_json_nobom, build_deferred_jsons

BASE_DIR = Path.cwd()
PACK_DIR = BASE_DIR / "Mifjpn-PT-Clouds-Refurbish-Bedrock-Shader"
MCPACK_PATH = BASE_DIR / "Mifjpn-PT-Clouds-Refurbish-Bedrock-Shader.mcpack"

def package_mcpack(src_dir: Path, mcpack_path: Path):
    if mcpack_path.exists():
        mcpack_path.unlink()
    with zipfile.ZipFile(mcpack_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for fp in sorted(src_dir.rglob("*")):
            if fp.is_file():
                zf.write(fp, fp.relative_to(src_dir).as_posix())

def main():
    t0 = time.perf_counter()
    if PACK_DIR.exists():
        shutil.rmtree(PACK_DIR)
    PACK_DIR.mkdir(parents=True, exist_ok=True)
    env_dir = PACK_DIR / "textures" / "environment"

    print("[1/4] Generating RenderDragon / Vibrant Visuals JSON pipeline (Bedrock 26.0+ / 1.26.0)...")
    build_deferred_jsons(PACK_DIR)

    print("[2/4] Raymarching 3D Volumetric Convective Cumulus (1024m base, 32km horizon, 4-tap 3D sun shadow)...")
    build_cubemap(env_dir, size=256)

    print("[3/4] Synthesizing self-shadowed clouds.png, limb-darkened sun, 8-phase moon & End nebula...")
    build_seamless_clouds_png(env_dir, size=256)
    build_sun_moon_end_sky(env_dir)
    build_pack_icon(PACK_DIR / "pack_icon.png")

    print("[4/4] Writing manifest.json (min_engine_version: [1, 26, 0]) and packaging .mcpack...")
    write_json_nobom(PACK_DIR / "manifest.json", {
        "format_version": 2,
        "header": {
            "name": "Mifjpn-PT Clouds Refurbish Shader (Bedrock)",
            "description": "3D Volumetric Convective Cumulus (1024m, 32km, 4-Tap Shadow) & Storm/Snow Atmosphere for Bedrock 26.0+",
            "uuid": str(uuid.uuid5(uuid.NAMESPACE_DNS, "mifjpn.pt.clouds.refurbish.bedrock.shader.header.v1")),
            "version": [1, 0, 0],
            "min_engine_version": [1, 26, 0]
        },
        "modules": [{
            "type": "resources",
            "uuid": str(uuid.uuid5(uuid.NAMESPACE_DNS, "mifjpn.pt.clouds.refurbish.bedrock.shader.module.v1")),
            "version": [1, 0, 0]
        }],
        "capabilities": ["pbr"]
    })

    package_mcpack(PACK_DIR, MCPACK_PATH)
    elapsed = time.perf_counter() - t0
    print(f"[OK] Built {PACK_DIR.name} in {elapsed:.2f}s -> {MCPACK_PATH.name} ({MCPACK_PATH.stat().st_size / 1024:.1f} KB)")

if __name__ == "__main__":
    main()
