const played = 26; // seconds: how long the kept play lasts; cast/keep.js writes it
// The cuts: which shot runs, and for how many seconds. 0-9 faces, 10-19 frogs, 20-29 sky, 30-39 the runner, 40-49 the two of them, 50-59 the ninja.
const cuts = {
film: [
  [20, 8.0], // dawn: a bird crosses the canopy, seen from above
  [10, 7.0], // a tree frog wakes on its leaf, gathers itself and leaps
  [0, 4.4],  // she stops mid-step; something moved
  [1, 3.6],  // only her eyes
  [11, 4.0], // two frogs on a log go, one after the other
  [21, 8.0], // the dark cloud comes over the ridge and its shadow takes the forest; the bird runs before it
  [2, 4.4],  // the old hunter reads the sky as the first drops find him
  [30, 5.0], // the first big drops land in a puddle on the path
  [31, 6.0], // the hunter runs through the trees
  [32, 6.0], // his boot comes down in the puddle, slowed right down
  [3, 5.8],  // the sky opens on her
  [33, 5.0], // he comes through the last leaves into the clearing
  [4, 5.0],  // he has found her
  [5, 4.4],  // she has seen him
  [12, 5.0], // a frog in the rain hops off into the puddle
  [22, 8.0], // the storm breaks; sun through it, and the bird again
  [40, 4.0], // the storm behind them, they walk on together
  [41, 2.6], // something ahead: a hand goes back for an arrow
  [42, 3.65], // and they run
  [6, 6.4],  // she lets the breath go; the title
],
// The five trailers, two minutes each, from trailers/scripts.py.
city: [
  [300, 7], // The city at dusk from above, lights coming on
  [301, 5], // Rain on a windscreen, wipers
  [302, 6], // A small red car waits under a bridge
  [303, 5], // The driver looks at the case on the seat
  [304, 5], // Blue lights in the mirror
  [305, 4], // The wheels spin
  [306, 6], // The chase begins: down a wide avenue
  [307, 6], // Through traffic, low on the bumper
  [308, 5], // Inside the car: hands on the wheel
  [309, 5], // Police cars slide round a corner
  [310, 6], // A tunnel: lights streaking
  [311, 5], // The chief on the radio
  [312, 6], // A narrow market street, boxes flying
  [313, 6], // From above: three police cars close in
  [314, 5], // The driver sees the raised bridge
  [315, 7], // The jump, slowed
  [316, 5], // Landing, sparks
  [317, 6], // The police stop at the edge
  [318, 7], // The car stops at a hospital; the case is handed over
  [319, 7], // The driver does not run: hands on the wheel, sirens coming; above, one dark hospital window lights up
  [320, 6], // Title
],
desert: [
  [400, 8], // Endless dunes at sunrise, the shadow of a plane
  [401, 6], // The plane, low over the sand
  [402, 6], // Inside the hold: soldiers in two rows
  [403, 5], // A young soldier turns a photograph over: a woman in a white coat
  [404, 6], // The captain leans in
  [405, 5], // The cockpit; the horizon goes brown
  [406, 7], // A wall of sand a kilometre high
  [407, 5], // Red light in the hold; they stand
  [408, 5], // The plane shakes; hands on straps
  [409, 6], // The ramp opens on light
  [410, 7], // They jump, slowed
  [411, 6], // Parachutes over the dunes
  [412, 6], // Boots on sand, a line of figures on a ridge
  [413, 6], // An empty mud-brick village, a door moving
  [414, 6], // A lantern in a window
  [415, 6], // The doctor and the children in the cellar; hers is the face in the photograph
  [416, 6], // They run for the plane as the storm comes
  [417, 6], // The plane rolls, wheels in sand
  [418, 6], // The captain is the last, hand held out
  [419, 3], // Black
  [420, 3], // Title, over the dunes of the first shot; the shadow of the plane crosses, going home
],
savannah: [
  [500, 8], // The savannah before sunrise, one tree, a small house
  [501, 6], // The father counts coins at a table by lamplight
  [502, 5], // The son is already dressed, waiting
  [503, 6], // They walk the red road with a handcart; giraffes far off
  [504, 7], // The fruit market wakes: colours, crates, awnings
  [505, 6], // The father bargains
  [506, 5], // The son smells a mango and nods
  [507, 6], // The crates are loaded on a small bus roof
  [508, 6], // The bus on the red road, dust, sunrise
  [509, 6], // Father and son on the back step, laughing
  [510, 6], // The bus breaks down; its little bulb horn drops in the dust and the son picks it up
  [511, 6], // They push the cart the rest of the way
  [512, 6], // They build the stall: poles, cloth, a painted sign
  [513, 6], // The son stacks mangoes in a pyramid
  [514, 6], // Nobody stops. Long shadows
  [515, 6], // Rain clouds; the father looks at the coins
  [516, 6], // One woman stops
  [517, 6], // She buys one mango; tastes it
  [518, 5], // A queue behind her
  [519, 3], // The son grins and squeezes the horn, now tied to the cart
  [520, 3], // Title
],
bells: [
  [600, 7], // A mountain temple in mist, a great bell
  [601, 5], // Only his eyes
  [602, 6], // Training at dawn: strikes against a wooden post
  [603, 5], // He falls on wet stone
  [604, 5], // The master looks down at him
  [605, 6], // Up again: kicks in the rain, slowed
  [606, 6], // Balancing on posts over water, cape in the wind
  [607, 5], // Hands binding with an old strip of red cloth
  [608, 6], // He runs across roofs at night
  [609, 6], // Lanterns go out one by one
  [610, 6], // The rival in red waits in the courtyard; a strip is torn from her sleeve
  [611, 6], // They circle
  [612, 6], // First exchange: fast blocks
  [613, 6], // High kick caught
  [614, 6], // A leap, slowed, cape open
  [615, 6], // Both thrown back; this time the ninja falls like water; both rise
  [616, 6], // Close: both breathing hard
  [617, 6], // They run at each other
  [618, 6], // Both in the air, slowed, about to strike
  [619, 3], // Black; one bell
  [620, 6], // Title
],
stag: [
  [700, 8], // Dawn over the canopy; the bird crosses
  [701, 6], // The cabin in its clearing, smoke, first light
  [702, 7], // Outside the cabin she draws her bow; the arrow misses the target
  [703, 6], // He corrects her elbow
  [704, 5], // Her eye along the arrow; she looses; it strikes the middle
  [705, 6], // Night in the cabin: he lays his father's piece of antler on the table
  [706, 6], // They walk into the trees with bows
  [707, 5], // A huge hoofprint filling with rain
  [708, 5], // Frogs go quiet and leap
  [709, 5], // Her eyes: something moved
  [710, 7], // The storm front takes the forest
  [711, 6], // He runs
  [712, 5], // The boot in the puddle, slowed
  [713, 5], // He finds her in the rain
  [714, 5], // She has seen it, behind him
  [715, 8], // The stag steps out of the mist, antlers like living branches
  [716, 6], // Both bows drawn
  [717, 6], // The stag looks at her, very close
  [718, 6], // Slowly she lowers her bow; he lowers his
  [719, 4], // It is gone; leaves settle, and the bird of the first shot crosses the gap where its antlers were
  [720, 3], // Title
],
talk: [
  [7, 5.1],  // a test of speech: hers
  [8, 8.3],  // and his
],
ninja: [
  [55, 2.2], // only his eyes; the cape in the wind
  [50, 3.0], // strikes, and a turn that throws the cape round
  [51, 2.9], // a high kick, slowed at its height
  [52, 2.7], // a leaping kick, at the camera, slowed in the air
  [53, 3.3], // a spinning kick, slowed in the air, and down into guard
],
// What the engine can do, one short clip each: ./make.sh clips
typing: [[810, 6]],     // hands on a keyboard
mug: [[830, 6]],        // a mug is lifted, drunk from and put back
crash: [[390, 5]],      // two cars at a crossing
spill: [[590, 5]],      // a crate goes over the edge of a table
trip: [[591, 5]],       // somebody runs into one
football: [[592, 7], [593, 5]], // a match, from the pitch and from behind the net
chat: [[594, 9]],       // four people stand and talk
day: [[391, 5], [392, 5]], // a street in the late sun
evening: [[393, 6]],    // the lamps have just come on
bikes: [[596, 2.75], [597, 2.25]], // a funeral among motorbikes
walkers: [[598, 4], [599, 6]], // people who find their own way
street: [[340, 6], [342, 5], [341, 5], [344, 7]], // a street that lives: crates carried in, a scooter that gives way, a red light
// Films written as text (films/*.txt): cast/film.js writes this list.
fur: [[2010, 3], [2011, 3.4], [2012, 2.1], [2013, 1.5]],
leopard: [[2020, 3], [2021, 2.6], [2022, 2.2], [2023, 2.2]],
strider: [[2032, 3.4], [2030, 2.7], [2031, 3.9]],
ride: [[2040, 2.4], [2041, 1.5], [2048, 2.7], [2051, 1.6], [2052, 1.8]], // on its back; on a rope over lava; a swarm; the leopard by a fire
bike: [[2060, 10.5]], // two mountain bicycles on a ridge over the sea, seen by the second rider
// films begin
breaking: [[1120, 4], [1121, 4], [1122, 5]],
extratime: [[1000, 9], [1001, 8], [1002, 7], [1003, 6], [1004, 6], [1005, 7], [1006, 6], [1007, 8], [1008, 5], [1009, 9], [1010, 7], [1011, 6], [1012, 6], [1013, 10], [1014, 6], [1015, 7], [1016, 6], [1017, 8], [1018, 5], [1019, 7], [1020, 5], [1021, 5], [1022, 8], [1023, 6], [1024, 5], [1025, 5], [1026, 7], [1027, 7], [1028, 6], [1029, 5], [1030, 5], [1031, 8], [1032, 5], [1033, 6], [1034, 6], [1035, 7], [1036, 6], [1037, 6], [1038, 8], [1039, 6], [1040, 7], [1041, 4], [1042, 5], [1043, 6], [1044, 6], [1045, 8], [1046, 6], [1047, 7], [1048, 5], [1049, 8], [1050, 5], [1051, 7], [1052, 8], [1053, 8], [1054, 8], [1055, 5], [1056, 11], [1057, 10], [1058, 5], [1059, 11], [1060, 9], [1061, 7], [1062, 9], [1063, 8], [1064, 5], [1065, 8], [1066, 8], [1067, 8], [1068, 5], [1069, 9], [1070, 10], [1071, 8], [1072, 10], [1073, 11], [1074, 10], [1075, 10], [1076, 8], [1077, 6], [1078, 6], [1079, 11], [1080, 6], [1081, 9], [1082, 5], [1083, 7], [1084, 6], [1085, 7], [1086, 11], [1087, 12]],
presentation: [[1041, 3.5, 0.4], [1100, 3.5], [1101, 3, 3.5], [1102, 8.5], [1103, 6], [1104, 2.6, 6], [1105, 3.6, 8.6], [1106, 5.4], [1072, 2.8, 0.1], [1029, 2.2, 0.2], [391, 2.2], [393, 2.1], [1044, 2.1, 0.6], [341, 5], [343, 4], [1069, 4], [1086, 4, 2], [1056, 4], [306, 1.8], [406, 1.8], [505, 1.8], [31, 1.8], [612, 1.8, 0.4], [1108, 1.1], [1109, 0.9, 1.1], [1110, 1.1, 2], [1112, 1.1], [1113, 1.1, 1.1], [1114, 1.1, 2.2], [1064, 4], [0, 2.9], [501, 1.4, 1.3], [318, 1.4, 1.8], [1059, 1.5, 5.6], [1000, 5], [1087, 5, 7]],
toycar: [[1200, 3.2], [1201, 3.4, 3.2], [1202, 3.4, 6.6]],
wild: [[1130, 5], [1131, 4], [1132, 4], [1135, 4], [1133, 4], [1134, 5]],
// films end
played: [[343, played]], // what somebody played in web/play.html and kept
};
// Another cut is asked for as lab.html?ninja, or CUT=ninja for farm.js.
const wanted = globalThis.CUT || (globalThis.location ? location.search.slice(1) : '');
export const edit = cuts[wanted] || cuts.film;
export const length = edit.reduce((a, [, d]) => a + d, 0);
export function pick(t) { let i = 0; while (i + 1 < edit.length && t >= edit[i][1] - 1e-4) t -= edit[i++][1]; return [edit[i][0], t + (edit[i][2] || 0)]; } // [shot, seconds, from]: a cut may begin inside a shot
