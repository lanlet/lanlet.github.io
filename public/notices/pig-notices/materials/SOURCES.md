# Mud material

Rob Tuytel photographed **Brown Mud 02**, distributed by Poly Haven under CC0 1.0. [Material and author](https://polyhaven.com/a/brown_mud_02) · [Asset license](https://polyhaven.com/license) · [Download manifest](https://api.polyhaven.com/files/brown_mud_02)

The game ships 1024 × 1024 WebP derivatives of the 1K diffuse, ambient occlusion, displacement, OpenGL normal, and roughness JPEGs. The color texture includes a subtle occlusion bake. The relief texture packs displacement in red, roughness in green, and an authored crack pattern in blue. The renderer displaces the mud surface and varies its moisture using the live wash mask.

## Moulded polymer and rim foam

The project created `molded-polymer.webp` and `rim-bubbles.webp` for the green grate. The polymer map packs the tool grain, directional abrasion and variation in the mould finish. The bubble atlas stores the coverage, cell walls, reflected light and bubble lifetimes of eight irregular clusters pinned to the drain lips. Both are original procedural material data.

## Cracked clay

Poly Haven distributes **Mud Cracked Dry 03** under CC0 1.0, including commercial use. Dimitrios Savva photographed the material and Dario Barresi processed it. [Material and credits](https://polyhaven.com/a/mud_cracked_dry_03) · [License](https://polyhaven.com/license) · [Source files](https://api.polyhaven.com/files/mud_cracked_dry_03)

The 1K JPEG diffuse and occlusion maps are combined in `cracked-clay-color.webp`. `cracked-clay-surface.webp` stores the two OpenGL normal components in red and green and the photographic displacement in blue. `src/assets/cracked-clay-height.bin` is a 128 × 128 area average of that displacement in scan order. It lets the erosion solver assign lower bond strength to the same fissures visible on the rendered plates.

## V0.2 concrete and environment light

The pen uses locally packaged derivatives of **Concrete Floor 02** by Rob Tuytel. The colour map is a 768-pixel WebP; the surface map combines OpenGL normal X/Y and roughness. The reflected lighting is the 1K HDR of **Empty Warehouse 01** by Sergej Majboroda. Both Poly Haven assets are CC0. Source-file MD5s were checked against the publisher's manifests before processing. [Concrete Floor 02](https://polyhaven.com/a/concrete_floor_02) · [Empty Warehouse 01](https://polyhaven.com/a/empty_warehouse_01) · [Poly Haven license](https://polyhaven.com/license)
