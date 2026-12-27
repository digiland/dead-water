# Parts of bloodshot

From https://github.com/anomalyco/bloodshot, commit 05275e29, MIT licence (`LICENSE` here). Written for Blood 0.0.23, and built unchanged with our 0.0.25, so both live in one workspace and our engine calls them like its own code.

| file | what it is | changed |
| --- | --- | --- |
| `src/cleave3d.blood` | cuts convex solids by planes | one test left out (it needs their mesh bank) |
| `src/tumble3d.blood` | throws rigid pieces, lets them knock together and come to rest; the same every time | two tests left out, for the same reason |
| `src/transform3d.blood` | vectors and transforms | no |
| `src/picture_qa.blood`, `src/flash_qa.blood` | count flashes the way the web's accessibility rules (WCAG 2.3.1) do, find black and frozen stretches | no |
| `src/flicker_qa.blood` | patches that differ for one frame, and how the picture moved from one frame to the next | no |
| `src/picture_tests.blood`, `src/blur.blood`, `src/measure.blood` | four tests and three small functions those need, cut out of their other files | no |
| `src/door.blood` | lets our engine call what `flicker_qa.blood` keeps to itself | written here |
| `src/rest.blood` | the few types and helpers those three need, cut out of their other files | put together here |
| `ui/` | two small functions that their files ask of their `ui` package, which is not public | written here |

Used by `src/eng_break.blood` (the film word `breaks`) and `src/eng_eyes.blood` (`check/eyes.js`). `blood test bloodshot` runs their tests.

What stays apart: their renderer draws through Metal, Vulkan and WebGPU in a native program, ours through WebGL in WebAssembly. Code that only calculates can be shared as it is; code that draws has to be written again for ours.
