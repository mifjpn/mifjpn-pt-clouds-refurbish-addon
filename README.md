# Mifjpn-PT Clouds Refurbish — Bedrock Shader Module

![Bedrock](https://img.shields.io/badge/Bedrock_Edition-26.0%2B-0078D4?style=flat-square)
![Engine](https://img.shields.io/badge/min__engine__version-1.26.0-1f6feb?style=flat-square)
![Pipeline](https://img.shields.io/badge/RenderDragon-Vibrant_Visuals_Flagship-8957e5?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-2ea043?style=flat-square)

Flagship **3D Volumetric Convective Cumulus & Storm/Snow Atmosphere Shader Module (`Mifjpn-PT-Clouds-Refurbish-Bedrock-Shader.mcpack`)** ported from [Mifjpn-PT-Clouds-Refurbish](https://github.com/mifjpn/Mifjpn-PT-Clouds-Refurbish) optical constants for **Minecraft Bedrock Edition 26.0+** (`min_engine_version: 1.26.0`, Windows Desktop & Mobile ARM).

Java版シリーズ最上位エディション [Mifjpn-PT-Clouds-Refurbish](https://github.com/mifjpn/Mifjpn-PT-Clouds-Refurbish)（高度1024m対流積雲タワー・32kmホライズン・4タップ3D太陽レイキャスト雲影・多段HDRデノイズ・嵐／積雪バイオーム保護）の光学定数を統合版 **Minecraft Bedrock Edition 26.0+**（RenderDragon / Vibrant Visuals）向けに移植した、純粋なフラッグシップ・シェーダーモジュールです。

---

## Key Features / 主な特徴

* **3D Volumetric Convective Cumulus Architecture (1024 m Base, 32 km Horizon)**
  * **6-Slice Volumetric Raymarch & 4-Tap 3D Sun Raycast Shadow**: Multi-scattering octave approximation, dual-lobe Henyey-Greenstein phase function, Beer-Powder self-shadowing, and 3600 m high-altitude cirrus canopy.
  * **Multi-Stage HDR Denoised Tone Curve**: HDR spatial pre-filtering paired with Hable / Filmic tone mapping (`VIBRANCE = 0.06`).
* **Vibrant Visuals / RenderDragon JSON Pipeline & Weather Protection**
  * Time-of-day directional, ambient & point-light color temperatures (`format_version: 1.26.0`, `orbital_offset_degrees: 325.0`, torch `#FF8538`).
  * **1024 m Cloud-Ceiling Volumetric Media & Snow/Storm Protection**: Dedicated `snow_fog_setting.json` bound to alpine & frozen biomes (`ice_plains`, `snowy_slopes`, `frozen_peaks`, `cold_taiga`) alongside Beer-Lambert `#268CD9` 12-octave water physics.
* **Procedural Environment Synthesis (Forward / Mobile Fallback)**
  * 6-face 3D raymarched volumetric cloud cubemap, 4-tap self-shadowed seamless `clouds.png`, limb-darkened sun, 8-phase moon atlas, and domain-warped End nebula synthesized via `NumPy` + `Pillow`.

---

## Architecture / モジュール構成

| Path | Description |
| :--- | :--- |
| **`Mifjpn-PT-Clouds-Refurbish-Bedrock-Shader.mcpack`** | Compiled Bedrock 26.0+ flagship volumetric cloud & atmosphere shader package |
| `Mifjpn-PT-Clouds-Refurbish-Bedrock-Shader/` | Unpacked RenderDragon JSONs & 3D-raymarched environment assets |
| `refurbish_sky.py` | 1024m–2150m 3D convective tower raymarcher, 4-tap 3D sun shadow & Chapman/Cobalt Ozone solver |
| `refurbish_textures.py` | 6-face volumetric cubemap, 4-tap shadowed `clouds.png`, sun, 8-phase moon, End nebula & icon generator |
| `refurbish_json.py` | Bedrock 26.0+ (`1.26.0`) lighting, Hable HDR grading, 12-octave water & snow/storm biome fog pipeline |
| `build_pt_refurbish_addon.py` | Clean build & `.mcpack` packaging orchestrator |

---

## Installation & Load Order / 導入と推奨ロード順

Import `Mifjpn-PT-Clouds-Refurbish-Bedrock-Shader.mcpack` into Minecraft Bedrock Edition 26.0+ and arrange **Active Resource Packs** from top to bottom:
（`.mcpack` を開くと、統合版へのインポートができます。リソースパック画面で**上から順**に配置してください。他の Mifjpn-PT シェーダーモジュールとは切り替えて使用します）

1. **`Mifjpn-PT-Clouds-Refurbish-Bedrock-Shader.mcpack`** — *Flagship 3D convective clouds, lighting, weather & water shader*
2. **[`Mifjpn-x128-FastLeaves.mcpack`](https://github.com/mifjpn/Mifjpn-x128-bedrock-texture)** *(Optional opaque PBR foliage overlay)*
3. **[`Mifjpn-x128-Texture.mcpack`](https://github.com/mifjpn/Mifjpn-x128-bedrock-texture)** *(Base 128x128 PBR material pack)*

---

## License

MIT License
