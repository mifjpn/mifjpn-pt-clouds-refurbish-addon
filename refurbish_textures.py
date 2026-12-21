from pathlib import Path
import numpy as np
from PIL import Image

from refurbish_sky import blur_2d_pad, fbm_2d, render_sky_and_volumetric_clouds

def build_cubemap(env_dir: Path, size: int = 256):
    u = np.linspace(-1.0 + 1.0 / size, 1.0 - 1.0 / size, size, dtype=np.float32)
    v = np.linspace(1.0 - 1.0 / size, -1.0 + 1.0 / size, size, dtype=np.float32)
    vv, uu = np.meshgrid(v, u, indexing="ij")
    ones = np.ones_like(uu)

    faces = [
        np.stack([uu, vv, ones], axis=-1),
        np.stack([ones, vv, -uu], axis=-1),
        np.stack([-uu, vv, -ones], axis=-1),
        np.stack([-ones, vv, uu], axis=-1),
        np.stack([uu, ones, -vv], axis=-1),
        np.stack([uu, -ones, vv], axis=-1),
    ]
    env_dir.mkdir(parents=True, exist_ok=True)
    for idx, fvec in enumerate(faces):
        dirs = fvec / np.linalg.norm(fvec, axis=-1, keepdims=True)
        srgb = render_sky_and_volumetric_clouds(dirs)
        rgb_u8 = np.clip(np.rint(srgb * 255.0), 0, 255).astype(np.uint8)
        rgba_u8 = np.concatenate([rgb_u8, np.full((size, size, 1), 255, dtype=np.uint8)], axis=-1)
        Image.fromarray(rgba_u8, mode="RGBA").save(env_dir / f"cubemap_{idx}.png", format="PNG", compress_level=5)

def build_seamless_clouds_png(env_dir: Path, size: int = 256):
    gy, gx = np.meshgrid(
        np.linspace(0.0, 16.0, size, endpoint=False, dtype=np.float32),
        np.linspace(0.0, 16.0, size, endpoint=False, dtype=np.float32),
        indexing="ij"
    )
    macro = fbm_2d(gx, gy, octaves=5, seed=67, period=16)
    turb = fbm_2d(gx * 2.0, gy * 2.0, octaves=4, seed=109, period=32)
    cauli = 1.0 - np.abs(turb * 2.0 - 1.0)
    conv_field = macro * 0.74 + cauli * 0.26

    tau = np.zeros_like(conv_field, dtype=np.float32)
    for tap in range(1, 5):
        off = tap * 0.14
        sh_m = fbm_2d(gx - off * 0.6, gy + off * 0.8, octaves=4, seed=67, period=16)
        tau += np.clip((sh_m - 0.48) * 2.4, 0.0, 1.0) * 0.25

    lit = np.exp(-tau * 1.15)
    alpha = np.clip((conv_field - 0.49) * 4.4, 0.0, 1.0)
    shade = 0.74 + 0.26 * lit
    rgb = np.stack([shade * 0.96, shade * 0.985, np.clip(shade * 1.025, 0.0, 1.0)], axis=-1)

    rgb_b = blur_2d_pad(rgb * 255.0, sigma=0.5, wrap=True)
    a_b = blur_2d_pad((alpha * 255.0)[..., None], sigma=0.5, wrap=True)
    rgba = np.concatenate([np.clip(np.rint(rgb_b), 0, 255), np.clip(np.rint(a_b), 0, 255)], axis=-1).astype(np.uint8)
    env_dir.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgba, mode="RGBA").save(env_dir / "clouds.png", format="PNG", compress_level=5)

def build_sun_moon_end_sky(env_dir: Path):
    env_dir.mkdir(parents=True, exist_ok=True)
    s = 128
    yy, xx = np.meshgrid(np.linspace(-1.0, 1.0, s, dtype=np.float32), np.linspace(-1.0, 1.0, s, dtype=np.float32), indexing="ij")
    r = np.sqrt(xx * xx + yy * yy)
    disc_r = 0.24
    mu_limb = np.sqrt(np.clip(1.0 - (r / disc_r) ** 2, 0.0, 1.0))
    limb = np.where(r <= disc_r, 0.38 + 0.62 * np.power(mu_limb, 0.45), 0.0)
    corona = np.exp(-r * 4.6) * 0.58 + np.exp(-r * 1.85) * 0.15
    sun_hdr = np.array([1.0, 0.96, 0.90], np.float32) * (limb[..., None] * 2.45) + np.array([1.0, 0.79, 0.49], np.float32) * corona[..., None]
    sun_srgb = np.clip(1.0 - np.exp(-sun_hdr * 1.3), 0.0, 1.0)
    sun_a = np.clip(np.max(sun_srgb, axis=-1, keepdims=True), 0.0, 1.0)
    sun_u8 = np.concatenate([np.clip(np.rint(sun_srgb * 255.0), 0, 255), np.clip(np.rint(sun_a * 255.0), 0, 255)], axis=-1).astype(np.uint8)
    Image.fromarray(sun_u8, mode="RGBA").save(env_dir / "sun.png", format="PNG", compress_level=5)

    cell = 64
    atlas = np.zeros((cell * 2, cell * 4, 4), dtype=np.uint8)
    my, mx = np.meshgrid(np.linspace(-1.0, 1.0, cell, dtype=np.float32), np.linspace(-1.0, 1.0, cell, dtype=np.float32), indexing="ij")
    mr2 = mx * mx + my * my
    in_m = mr2 <= 0.62 ** 2
    sx, sy = mx / 0.62, my / 0.62
    sz = np.sqrt(np.clip(1.0 - sx * sx - sy * sy, 0.0, 1.0))
    maria = fbm_2d((sx + 2.2) * 3.2, (sy + 1.8) * 3.2, octaves=4, seed=223)
    albedo = 0.68 + 0.32 * np.clip((maria - 0.42) * 2.2, 0.0, 1.0)

    for idx, ph in enumerate([0.0, 0.25, 0.50, 0.75, 1.0, 1.25, 1.50, 1.75]):
        ang = ph * np.pi
        ndotl = np.clip(sx * np.sin(ang) + sz * np.cos(ang), 0.0, 1.0)
        val = albedo * (np.power(ndotl, 0.75) * 0.94 + 0.06)
        glow = np.exp(-np.sqrt(mr2) * 3.8) * 0.14 * (0.3 + 0.7 * float(np.cos(ang) * 0.5 + 0.5))
        rgb = np.where(in_m[..., None], np.stack([val * 0.92, val * 0.95, val * 1.0], axis=-1), np.array([0.55, 0.68, 0.95], np.float32) * glow[..., None])
        alpha = np.where(in_m, 1.0, np.clip(glow * 1.6, 0.0, 1.0))[..., None]
        tile = np.concatenate([np.clip(np.rint(np.clip(rgb, 0.0, 1.0) * 255.0), 0, 255), np.clip(np.rint(alpha * 255.0), 0, 255)], axis=-1).astype(np.uint8)
        r_i, c_i = idx // 4, idx % 4
        atlas[r_i * cell:(r_i + 1) * cell, c_i * cell:(c_i + 1) * cell] = tile
    Image.fromarray(atlas, mode="RGBA").save(env_dir / "moon_phases.png", format="PNG", compress_level=5)

    es = 128
    ey, ex = np.meshgrid(np.linspace(0.0, 8.0, es, endpoint=False, dtype=np.float32), np.linspace(0.0, 8.0, es, endpoint=False, dtype=np.float32), indexing="ij")
    w1 = fbm_2d(ex, ey, octaves=4, seed=313, period=8)
    w2 = fbm_2d(ex + 3.1, ey + 1.7, octaves=4, seed=337, period=8)
    neb = fbm_2d(ex + w1 * 1.6, ey + w2 * 1.6, octaves=5, seed=367, period=8)
    end_rgb = (
        np.array([0.04, 0.02, 0.07], np.float32)
        + np.array([0.21, 0.09, 0.34], np.float32) * np.clip((neb - 0.38) * 2.2, 0.0, 1.0)[..., None]
        + np.array([0.13, 0.30, 0.28], np.float32) * np.clip((w1 - 0.58) * 2.5, 0.0, 1.0)[..., None]
    )
    end_u8 = np.concatenate([np.clip(np.rint(np.power(np.clip(end_rgb, 0.0, 1.0), 1.0 / 2.2) * 255.0), 0, 255), np.full((es, es, 1), 255)], axis=-1).astype(np.uint8)
    Image.fromarray(end_u8, mode="RGBA").save(env_dir / "end_sky.png", format="PNG", compress_level=5)

def build_pack_icon(dst_png: Path):
    ic = 128
    vy = np.linspace(0.74, -0.45, ic, dtype=np.float32)
    vx = np.linspace(-0.66, 0.66, ic, dtype=np.float32)
    yy, xx = np.meshgrid(vy, vx, indexing="ij")
    dirs = np.stack([xx, np.abs(yy) + 0.02, np.ones_like(xx)], axis=-1)
    dirs = dirs / np.linalg.norm(dirs, axis=-1, keepdims=True)
    sky_view = render_sky_and_volumetric_clouds(dirs)

    is_water = yy < -0.02
    wt = np.clip((-0.02 - yy) / 0.43, 0.01, 1.0)
    ripple = np.sin(26.0 / wt + xx * 18.0) * 0.018
    rx_idx = np.clip((np.arange(ic)[None, :] + (ripple * ic).astype(np.int32)), 0, ic - 1)
    ry_idx = np.clip(((-0.02 + (-0.02 - yy)) - 0.74) / (-0.45 - 0.74) * (ic - 1), 0, ic - 1).astype(np.int32)
    refl = sky_view[ry_idx, rx_idx]
    fres = np.power(1.0 - wt, 3.2)[..., None]
    water = np.array([0.04, 0.22, 0.43], dtype=np.float32) * (1.0 - fres) + refl * (0.38 + 0.62 * fres)

    out = np.where(is_water[..., None], water, sky_view)
    u8 = np.concatenate([np.clip(np.rint(np.clip(out, 0.0, 1.0) * 255.0), 0, 255), np.full((ic, ic, 1), 255)], axis=-1).astype(np.uint8)
    dst_png.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(u8, mode="RGBA").save(dst_png, format="PNG", compress_level=5)
