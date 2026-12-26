# Parts of bloodshot

From https://github.com/anomalyco/bloodshot, commit 05275e29, MIT licence (`LICENSE` here). Written for the same Blood, 0.0.23, so both live in one workspace and our engine calls them like its own code.

| file | what it is | changed |
| --- | --- | --- |
| `src/cleave3d.blood` | cuts convex solids by planes | one test left out (it needs their mesh bank) |
| `src/tumble3d.blood` | throws rigid pieces, lets them knock together and come to rest; the same every time | two tests left out, for the same reason |
| `src/transform3d.blood` | vectors and transforms | no |
| `src/rest.blood` | the few types and helpers those three need, cut out of their other files | put together here |
| `ui/` | two small functions that their files ask of their `ui` package, which is not public | written here |

Used by `src/eng_break.blood` (the film word `breaks`). `blood test bloodshot` runs their tests.

What stays apart: their renderer draws through Metal, Vulkan and WebGPU in a native program, ours through WebGL in WebAssembly. Code that only calculates can be shared as it is; code that draws has to be written again for ours.
