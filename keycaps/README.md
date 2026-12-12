# ULP KLP Lamé keycaps

[KLP Lamé](https://github.com/braindefender/KLP-Lame-Keycaps) (Choc size, 17.5 x 16.5 mm) tops on the Cherry MX ULP
mount of the Chicago Steno 18x17 caps (r3 cap): skirt, clips and fin are the CS ones up to
just above the underside plate, everything above is KLP Lamé with its Choc stem cut off and the hollow filled.
The square CS skirt is rounded to 4 mm corners and lofted from 0.5 mm up into the rounder KLP walls, keeping
>= 0.8 mm of wall around the ULP pocket (one local spot 0.6 mm). Clips, fin and pocket are unchanged.

| File                  | Height  |
| :-------------------- | :------ |
| `*_Normal`            | 4.77 mm |
| `*_Normal_Homing`     | 4.77 mm |
| `*_Normal_Tilted`     | 7.74 mm |
| `*_Thumb`             | 4.77 mm |
| `*_Thumb_Homing`      | 4.77 mm |
| `*_Saddle`            | 4.68 mm |
| `*_Saddle_Homing`     | 4.68 mm |
| `*_Saddle_Tilted`     | 7.74 mm |

Tilted: high edge on +y (same side as the fin). Thumb: cut on -y. Thumb Homing is not in KLP: Normal Homing's
bumps on the Thumb top. Print top up, ULP mount on the plate.

KLP's Choc-size Saddle Tilted mesh/STEP has a crack at the front cut, so `build.py` rebuilds it as Normal Tilted
minus everything above the Saddle Tilted top (0.05 mm ray-cast grid).

The CS mount has zero-width slits inside the skirt walls and surfaces touching along lines (modelling artifacts).
`clean()` collapses sub-0.001 mm edges and nudges coincident vertices 0.001 mm apart, so the STLs stay manifold after
the slicer welds the float32 vertices (0 non-manifold edges; max deviation from the unsimplified mesh 0.034 mm).

Rebuild:

```
git clone --depth 1 https://github.com/braindefender/KLP-Lame-Keycaps /tmp/klp
python3 build.py /tmp/klp chicago-steno.3mf .   # the Chicago Steno 3MF is not in this repo
```

Needs trimesh, shapely, numpy, scipy, manifold3d (rtree for ray casting).

## License

The STLs are licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) (full text in
`../LICENSES/CC-BY-SA-4.0.txt`), `build.py` is MIT. They are adapted from "KLP Lamé Keycaps" by Nikita Shirokov (braindefender),
https://github.com/braindefender/KLP-Lame-Keycaps, also CC BY-SA 4.0.
Changes: Choc stem and hollow underside removed, the top joined to a Cherry MX ULP mount, Saddle Tilted rebuilt from
Normal Tilted.
