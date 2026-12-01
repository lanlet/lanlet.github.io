# Compacted soil

Eye-candy.xyz created the **Mud Forest** scan. The two 768 × 768 WebP derivatives in this directory use the CC0 material published by Poly Haven. The brushed paste retains small organic inclusions from the diffuse map, while the upper crust uses the two normal components and displacement to catch light along broken edges. The floor shader reduces the saturation of the plant matter. [Material and artist](https://polyhaven.com/a/mud_forest) · [Poly Haven license](https://polyhaven.com/license) · [Source manifest](https://api.polyhaven.com/files/mud_forest)

The 1K JPEG sources were checked against the publisher’s MD5 hashes. The color combines diffuse and 28% multiplied ambient occlusion. The packed relief map stores OpenGL normal X/Y and displacement in RGB.

| Source | MD5 |
| --- | --- |
| Diffuse | `d3ea8fc962bbf54d66fc5723cd0096c1` |
| AO | `82ebc4c779fd8537e2f7689731ffb1a3` |
| nor_gl | `6e2f0d15fdf402ca5221f63d0bfbeb60` |
| Displacement | `8d668134dbed8d382643e5080ae0fedf` |

## Wet ground clay

`wet-clay.webp` derives from ambientCG **Ground025**, a surface-photogrammetry scan of wet brown clay. It is used only by the two ground materials; pig materials retain their existing maps. [Official asset](https://ambientcg.com/view?id=Ground025) · [Official CC0 1.0 license](https://docs.ambientcg.com/license/) · [1K JPG source archive](https://ambientcg.com/get?file=Ground025_1K-JPG.zip).

RGB contains the source Color map, resized to 768 × 768 with Lanczos; alpha contains the independently resized Roughness map (linear, unaffected by sRGB decoding). Saved as WebP with color quality 86 and lossless alpha. A single shared GPU texture supplies photographed paste color and roughness without another normal-map sampler. The existing Poly Haven relief supplies grain and dry crust structure.

Downloaded 2026-11-29. SHA-256 of extracted source files:

| Source | SHA-256 |
| --- | --- |
| Ground025_1K-JPG_Color.jpg | `0ddf28883b8e833045950a3497267d76aabd9432426e0df2a7814efbe035fe10` |
| Ground025_1K-JPG_Roughness.jpg | `3454f1f7cc8684890789223ff5f024765fc0bdcba48cc6a866b5ca19bd2d41bb` |

## Organic buildup

`organic-buildup.webp` uses the **Brown Mud 03** diffuse scan published by Poly Haven under CC0. Its soft, dark clumping serves as the visual analogue for accumulated organic grime. The 1K source JPEG matched the publisher's MD5 `b99d14c26debf660457b9497f2facec6`. The derivative is a Lanczos-resized 768 × 768 sRGB WebP at quality 88. [Asset](https://polyhaven.com/a/brown_mud_03) · [CC0 license](https://polyhaven.com/license) · [Source manifest](https://api.polyhaven.com/files/brown_mud_03)

Textures.com SoilRough0041 was used as visual reference. No image from that resource is bundled. [Reference](https://www.textures.com/download/soil-rough-0041/9522)
