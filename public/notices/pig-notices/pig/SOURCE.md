# Piglet model

The original model is **Pig v1**, published by **tevy.dev** on 2026-10-29. The author released the mesh, skin, textures and animation under **CC0 1.0 Universal**. The published manifest, the glTF copyright field and the SHA-256 digest identify the licensed file. CC0 allows copying, adapting, commercial use and redistribution. The CC0 legal text is included as `CC0-1.0.txt`.

- [Creator’s model page](https://tevy.dev/models/pig)
- [Creator’s version manifest](https://tevy.dev/models/pig.json)
- [Pinned original LOD0 GLB](https://tevy.dev/models/pig/v1/lod0.glb)
- [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/)

Original LOD0 SHA-256 `38030debd73aab864eb458ac70b4add4de776b76db84a44e539f63a2f80985ae`

The bundled `piglet.glb` retains the 16,000-triangle mesh, 29 deforming joints, metallic/roughness material and the authored `idle`, `root` (rooting/sniffing) and `walk` animation clips. Pig Wash ASMR decoded the geometry and textures offline into standard glTF buffers, JPEG and PNG. The base-color atlas has adjusted skin and ear tones, preserved bristle contrast and localized dried mud around the lower legs and flanks. The exposed forehead retouch follows the pig's skin when the ears lift. A fourth `settle` pose folds the four leg chains and lowers the pelvis for lying rest.

The game applies juvenile proportions, corneal highlights, a breathing layer, blinking, and a head/ear/tail response on top of the rig. The pig faces local +Z and stands on the XZ plane. The V0.1.3 juvenile was about 0.64 m long. In VNext the posed animal measures about 0.898 m long, 0.291 m wide and 0.496 m high in its alert posture. Mud, wetness and soft-body pressure response are added at runtime.

## V0.2 animation and source review

V0.2 uses the three existing source clips and the project's settle pose. Its Three.js mixer also plays the head, neck and jaw rotations from the rooting clip as a separate additive action. Shorter strides, world-space hoof contacts, curved turns, asynchronous ear movements, a lateral rest pose and the return to standing are implemented on this rig.

On 2026-11-28 we fetched the publisher's version manifest and original LOD0 file again. Its SHA-256 matched the value above. CC0 sections 2 and 3 cover the publisher's copyright and related rights for any purpose. That grant covers our AI-assisted adaptation of the rig and redistribution of the adapted GLB in the game and source archive. [Version manifest](https://tevy.dev/models/pig.json) · [CC0 legal text](https://creativecommons.org/publicdomain/zero/1.0/legalcode.en)

The following public listings informed the movement review. Only the tevy-derived asset ships.

| Candidate | Motion and rights reviewed on 2026-11-28 |
| --- | --- |
| Radik Bilalov, Piglet | The published 65+ animations include lateral walking, turning, root motion and transitions into and out of lying. Fab displays “Allows usage with AI: No”. The creator's CGTrader listing showed USD 30 under its Royalty Free License (no AI). The demonstration was a reference. [Fab](https://www.fab.com/listings/a5437b22-1bfe-4f0f-9144-6e75da7b8697) · [Creator’s demo](https://youtu.be/2Zd08ThmEPE) · [CGTrader](https://www.cgtrader.com/3d-models/animal/mammal/piggy-b32d76e7-d6b6-4b2f-a1e1-d5458edaa167) |
| Animated Pig | Its 24 GLB clips include separate rooting, lying and standing transitions, turns and a shake. Fab displays “Allows usage with AI: Yes”. The preview supplied neither a checkout price nor a license for delivering the raw GLB in this project’s public source archive. [Fab](https://www.fab.com/listings/bcbfab4a-e14b-48ad-a940-580ca2ef417b) · [Fab licensing terms](https://www.fab.com/eula) |
| PROTOFACTOR, PIG | The studio lists 13 clips, including three root-motion variants, at USD 14.99 on its own store. The corresponding Fab listing displays “Allows usage with AI: No”. [Studio store](https://protofactor.biz/product/pig/) · [Fab](https://www.fab.com/listings/1a7646b9-c537-41b6-901f-b5c53cf40e98) |
