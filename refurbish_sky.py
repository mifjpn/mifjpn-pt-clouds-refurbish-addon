import warnings
from pathlib import Path
import numpy as np
from PIL import Image

warnings.filterwarnings("ignore", category=UserWarning, module="PIL")

SUN_ALT_DEG = 26.0
SUN_AZ_DEG = -35.0
RAYLEIGH_BETA = np.array([5.8e-6, 13.5e-6, 33.1e-6], dtype=np.float32)
OZONE_BETA = np.array([3.55e-6, 3.30e-6, 0.15e-6], dtype=np.float32)
MIE_BETA = 2.1e-5

R_PLANET = 6371000.0
CONV_BASE_ALT = 1024.0
CONV_TOP_ALT = 2150.0
CONV_MAX_DIST = 32000.0
CIRRUS_ALT = 3600.0

def make_gauss_kernel_1d(sigma: float) -> np.ndarray:
    if sigma <= 0.0:
        return np.array([1.0], dtype=np.float32)
    r = max(1, int(np.ceil(sigma * 2.5)))
    x = np.arange(-r, r + 1, dtype=np.float32)
    k = np.exp(-0.5 * (x / sigma) ** 2)
    return (k / np.sum(k)).astype(np.float32)

def blur_2d_pad(arr: np.ndarray, sigma: float, wrap: bool = True) -> np.ndarray:
    arr3 = np.atleast_3d(arr.astype(np.float32))
    kernel = make_gauss_kernel_1d(sigma)
    r = len(kernel) // 2
    if r == 0:
        return arr3
    h, w, c = arr3.shape
    mode = "wrap" if wrap else "edge"
    px = np.pad(arr3, pad_width=((0, 0), (r, r), (0, 0)), mode=mode)
    ox = np.zeros((h, w, c), dtype=np.float32)
    for i, wt in enumerate(kernel):
        ox += wt * px[:, i:i + w, :]
    py = np.pad(ox, pad_width=((r, r), (0, 0), (0, 0)), mode=mode)
    oy = np.zeros((h, w, c), dtype=np.float32)
    for i, wt in enumerate(kernel):
        oy += wt * py[i:i + h, :, :]
    return oy

def hable_partial(x: np.ndarray) -> np.ndarray:
    A, B, C, D, E, F = 0.15, 0.50, 0.10, 0.20, 0.02, 0.30
    return ((x * (A * x + C * B) + D * E) / (x * (A * x + B) + D * F)) - E / F

def filmic_tonemap_srgb(hdr: np.ndarray, exposure: float = 1.10, vibrance: float = 0.06) -> np.ndarray:
    v = np.maximum(hdr * exposure, 0.0)
    white_scale = 1.0 / hable_partial(np.array(11.2, dtype=np.float32))
    mapped = np.clip(hable_partial(v * 2.0) * white_scale, 0.0, 1.0)
    luma = mapped[..., 0:1] * 0.2126 + mapped[..., 1:2] * 0.7152 + mapped[..., 2:3] * 0.0722
    sat = np.max(mapped, axis=-1, keepdims=True) - np.min(mapped, axis=-1, keepdims=True)
    mapped = np.clip(luma + (mapped - luma) * (1.0 + vibrance * (1.0 - sat)), 0.0, 1.0)
    return np.power(mapped, 1.0 / 2.2)

def sun_direction() -> np.ndarray:
    alt = np.deg2rad(SUN_ALT_DEG)
    az = np.deg2rad(SUN_AZ_DEG)
    d = np.array([np.cos(alt) * np.sin(az), np.sin(alt), np.cos(alt) * np.cos(az)], dtype=np.float32)
    return d / np.linalg.norm(d)

def hash2(ix: np.ndarray, iy: np.ndarray, seed: int) -> np.ndarray:
    n = (ix * 73856093) ^ (iy * 19349663) ^ (seed * 83492791)
    n = (n ^ (n >> 13)) * 1274126177
    n = (n ^ (n >> 16)) & 0x7FFFFFFF
    return n.astype(np.float32) / 2147483647.0

def value_noise_2d(x: np.ndarray, y: np.ndarray, seed: int, period: int = 0) -> np.ndarray:
    xi = np.floor(x).astype(np.int64)
    yi = np.floor(y).astype(np.int64)
    xf = (x - np.floor(x)).astype(np.float32)
    yf = (y - np.floor(y)).astype(np.float32)
    u = xf * xf * (3.0 - 2.0 * xf)
    v = yf * yf * (3.0 - 2.0 * yf)
    if period > 0:
        x0, x1 = np.mod(xi, period), np.mod(xi + 1, period)
        y0, y1 = np.mod(yi, period), np.mod(yi + 1, period)
    else:
        x0, x1 = xi, xi + 1
        y0, y1 = yi, yi + 1
    c00, c10 = hash2(x0, y0, seed), hash2(x1, y0, seed)
    c01, c11 = hash2(x0, y1, seed), hash2(x1, y1, seed)
    return (c00 * (1.0 - u) + c10 * u) * (1.0 - v) + (c01 * (1.0 - u) + c11 * u) * v

def fbm_2d(x: np.ndarray, y: np.ndarray, octaves: int = 5, seed: int = 23, period: int = 0) -> np.ndarray:
    val = np.zeros_like(x, dtype=np.float32)
    amp, freq, p = 0.5, 1.0, period
    for i in range(octaves):
        val += amp * value_noise_2d(x * freq, y * freq, seed + i * 37, period=p)
        freq *= 2.0
        amp *= 0.5
        p = p * 2 if p > 0 else 0
    return val

def sphere_shell_dist(dy: np.ndarray, alt_m: float) -> np.ndarray:
    b = R_PLANET * dy
    c = -(2.0 * R_PLANET * alt_m + alt_m * alt_m)
    return -b + np.sqrt(np.maximum(b * b - c, 0.0))

def convective_density_3d(px: np.ndarray, pz: np.ndarray, h_norm: np.ndarray) -> np.ndarray:
    macro = fbm_2d(px * 0.00024, pz * 0.00024, octaves=5, seed=61)
    turbulence = fbm_2d(px * 0.00082 + 9.4, pz * 0.00082 - 5.1, octaves=4, seed=107)
    cauliflower = 1.0 - np.abs(turbulence * 2.0 - 1.0)
    field = macro * 0.74 + cauliflower * 0.26

    base_ramp = np.clip(h_norm / 0.14, 0.0, 1.0)
    top_cap = np.clip((field - 0.44) * 2.9, 0.0, 1.0)
    vertical_env = base_ramp * np.clip(1.0 - h_norm / np.maximum(top_cap, 0.08), 0.0, 1.0)
    return np.clip((field - 0.47) * 3.8, 0.0, 1.0) * vertical_env

def render_sky_and_volumetric_clouds(dirs: np.ndarray) -> np.ndarray:
    sdir = sun_direction()
    dx, dy, dz = dirs[..., 0], dirs[..., 1], dirs[..., 2]
    mu = dx * sdir[0] + dy * sdir[1] + dz * sdir[2]

    zenith_cos = np.clip(dy, -0.25, 1.0)
    airmass = 1.0 / (np.maximum(zenith_cos, 0.035) + 0.15 * np.power(np.maximum(zenith_cos + 0.08, 0.01), -0.8))
    hr, hm, ho = 8400.0, 1250.0, 14500.0
    tau = (
        RAYLEIGH_BETA[None, None, :] * (hr * airmass[..., None])
        + OZONE_BETA[None, None, :] * (ho * airmass[..., None] * 1.30)
        + MIE_BETA * (hm * airmass[..., None])
    )
    trans_sky = np.exp(-np.clip(tau, 0.0, 16.0))
    phase_r = (3.0 / (16.0 * np.pi)) * (1.0 + mu * mu)
    g = 0.79
    phase_m = (1.0 - g * g) / (4.0 * np.pi * np.power(1.0 + g * g - 2.0 * g * mu, 1.5))

    sun_irr = np.array([1.38, 1.29, 1.20], dtype=np.float32) * 15.8
    inscatter = RAYLEIGH_BETA[None, None, :] * (hr * phase_r[..., None]) * 1.30 + MIE_BETA * (hm * phase_m[..., None]) * 0.23
    sky_hdr = sun_irr * inscatter * (1.0 - trans_sky) / np.maximum(tau, 1e-5)
    sky_hdr += np.exp(-np.abs(dy) * 7.2)[..., None] * np.array([0.44, 0.58, 0.85], dtype=np.float32)

    ground_t = np.clip(-dy * 4.5, 0.0, 1.0)[..., None]
    sky_hdr = sky_hdr * (1.0 - ground_t) + np.array([0.09, 0.18, 0.33], dtype=np.float32) * ground_t
    above = dy > 0.003

    t_cir = sphere_shell_dist(np.maximum(dy, 0.003), CIRRUS_ALT)
    cx_hi, cz_hi = dx * t_cir * 0.00021, dz * t_cir * 0.00021
    warp_hi = fbm_2d(cx_hi * 0.65 + 3.7, cz_hi * 0.65 - 2.3, octaves=3, seed=113)
    streaks = fbm_2d(cx_hi * 2.5 + warp_hi * 1.9, cz_hi * 0.6 - warp_hi * 0.85, octaves=4, seed=157)
    cir_d = np.where(above, np.clip((streaks - 0.57) * 2.4, 0.0, 1.0) * np.exp(-t_cir / 64000.0), 0.0)
    cir_col = np.array([1.18, 1.21, 1.29], dtype=np.float32) * (0.65 + 0.55 * np.power(np.clip(mu * 0.5 + 0.5, 0.0, 1.0), 3.0))[..., None]
    sky_hdr = sky_hdr * (1.0 - cir_d[..., None] * 0.44) + cir_col * (cir_d[..., None] * 0.44)

    dy_safe = np.maximum(dy, 0.003)
    t0 = sphere_shell_dist(dy_safe, CONV_BASE_ALT)
    t1 = sphere_shell_dist(dy_safe, CONV_TOP_ALT)
    in_range = above & (t0 < CONV_MAX_DIST)
    dist_fade = np.clip(1.0 - (t0 / CONV_MAX_DIST) ** 2, 0.0, 1.0)

    n_steps = 6
    dt = np.minimum((t1 - t0) / float(n_steps), 950.0)
    trans_c = np.ones_like(dy, dtype=np.float32)
    scat_c = np.zeros_like(sky_hdr, dtype=np.float32)

    hg_fwd = (1.0 - 0.65 ** 2) / (4.0 * np.pi * np.power(1.0 + 0.65 ** 2 - 2.0 * 0.65 * mu, 1.5))
    hg_back = (1.0 - (-0.28) ** 2) / (4.0 * np.pi * np.power(1.0 + (-0.28) ** 2 - 2.0 * (-0.28) * mu, 1.5))
    dual_phase = 0.72 * hg_fwd + 0.28 * hg_back

    for s_idx in range(n_steps):
        h_frac = (s_idx + 0.5) / float(n_steps)
        t_cur = t0 + (t1 - t0) * h_frac
        px = dx * t_cur
        pz = dz * t_cur
        h_val = np.full_like(px, h_frac)

        dens = convective_density_3d(px, pz, h_val) * dist_fade
        dens = np.where(in_range, dens, 0.0)

        tau_sun = np.zeros_like(dens, dtype=np.float32)
        for tap in range(1, 5):
            step_m = tap * 185.0
            sh_h = h_frac + (sdir[1] * step_m) / (CONV_TOP_ALT - CONV_BASE_ALT)
            valid_sh = sh_h < 1.0
            sh_dens = convective_density_3d(px + sdir[0] * step_m, pz + sdir[2] * step_m, np.clip(sh_h, 0.0, 1.0))
            tau_sun += np.where(valid_sh, sh_dens * 0.42, 0.0)

        beer_direct = np.exp(-tau_sun * 1.65)
        beer_ms = 0.34 * np.exp(-tau_sun * 0.42)
        powder = 1.0 - 0.52 * np.exp(-dens * 3.8)
        sun_vis = (beer_direct + beer_ms) * powder

        direct_col = np.array([1.55, 1.46, 1.35], dtype=np.float32) * (sun_vis * (0.52 + 1.85 * dual_phase))[..., None]
        sky_bounce = np.array([0.24, 0.37, 0.60], dtype=np.float32) * (0.38 + 0.62 * h_frac)
        slice_rad = direct_col + sky_bounce

        sigma_ext = dens * 0.0046
        step_tr = np.exp(-sigma_ext * dt)
        scat_c += trans_c[..., None] * (1.0 - step_tr)[..., None] * slice_rad
        trans_c *= step_tr

    aerial = np.exp(-t0 / 21000.0)[..., None]
    cloud_alpha = (1.0 - trans_c)[..., None]
    cloud_shaded = sky_hdr * (1.0 - aerial) * cloud_alpha + scat_c * aerial
    combined_hdr = sky_hdr * trans_c[..., None] + cloud_shaded
    denoised_hdr = combined_hdr * 0.82 + blur_2d_pad(combined_hdr, sigma=0.55, wrap=False) * 0.18
    return filmic_tonemap_srgb(denoised_hdr, exposure=1.10, vibrance=0.06)
