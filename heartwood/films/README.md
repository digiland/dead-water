# Films written as text

A film is a text file in this folder. The engine reads it, plays it and draws it; the program is not built again.

    ./make.sh films                       # after a change: packs the films, lets the walkers walk
    GPU=1 ./make.sh extratime 4           # draws extratime.txt and makes the video
    SHOTS=1069 GPU=1 ./make.sh extratime  # one shot

West is -x, north is +z, metres and seconds. `#` begins a remark. Every line acts from the moment it names; between two keys of the same thing the engine leads it softly from one to the other.

## Who, what, where

| line | what it does |
| --- | --- |
| `cast NAME face= body= dye= hat= tall= build= detail=` | somebody of the film: a face, whose body, which colours; `build=.9` makes that body fuller, `hat=combed` is full hair combed back into a bun, `hat=loose` hair to the collar that hangs and swings with the head; `body=player` and `body=playerher` are football kit: `dye=1000007` is number 7 of the reds, `10001..` the blues, `10002..` a keeper with gloves |
| `let NAME number` | a name for a number |
| `do NAME` ... `done`, `use NAME a b key=v` | lines used again and again; `$1` and `$key` are filled in |
| `shot N seconds SET HOUR wet= rain= lit= exposure= slow= shake= fade= title=` | begins a shot. Sets: street pitch van blank lava. Hours: gold dusk evening rain dark wet dawn |
| `who NAME x z yaw y=` | they are in the shot, standing there |
| `thing NAME MESH a= b= size=` and `place NAME t x y z yaw= pitch= roll= own=WHO` | a thing and its keys; `own=` is measured from that person, so it goes where they go |
| `place NAME t ear own=WHO` | the same, where such a thing is usually held: `typing` `reading` `ear` for a phone, `sip` for a mug, `cradle` for a ball, `carried` for a crate; `tall=.76` for a child |
| | Things of the kit that need no making: `stall goal cart fruit stairs`, and `namedball`, the ball with a name painted on it |
| `car NAME KIND ink= who=`, `drive NAME t x z yaw= steer=` | a car, its way, and who drives it |

## What people do

| line | what it does |
| --- | --- |
| `go NAME x z fast= wait= face=` | they walk or run there by themselves, round each other and round what stands about; `wait` is how long they stay once they are there (all of it starts two seconds before the shot; to set off later, first `go` to where you stand and `wait`) |
| `does NAME t sit/kneel/crouch amount= lean= arms=` | a way of being; `amount` of sit is the height of the seat, `sits=slack/back/on` how one sits on it: let go, leaning back, elbows towards the knees; `front` how far its edge is before the hips and `deep` how thick it is, so that legs stay out of it |
| `does NAME t gone` | they are not there from then on; for a cut inside a shot, after which somebody else is to stand in their place |
| `does NAME t leap amount=` | jumps up, `amount` metres high; `t` is when the feet leave the ground, the gathering before it and the landing after it come by themselves |
| `sits=astride`, `sit` with `amount` under .14 | on somebody's shoulders; on the ground, one leg out and the other knee drawn up |
| `look NAME t WHOM` or `x,y,z`, `ball`, `lens` | eyes first, then the head |
| `feel NAME t smile= laugh= brows= fear= grief= will= relief= shut= open=` | the face |
| `says NAME t LINE talk=` | a recorded line; lips and hands follow the sound |
| `hold NAME THING HOW from to hands=1/2/3` | takes hold: `HOW` is how such a thing is held (rail pole mug bottle fruit ball dish crate typing ear phone note wheel horn pick roll knob knob-small box; `dish` lies on both open hands); 1 left, 2 right, 3 both |
| `rests NAME PLACE from to hands=1/2/3 on=OTHER ease=` | lays hands on a body: `head` (both on top: it cannot be true), `chest`, `knees`, `hips`, `brim` (of the cap), `edge` (of what they sit on), `floor` (propped behind); on somebody else `back` (a hug), `shoulder`, `shins` (of a child carried on the shoulders). The hand finds the clothes and stays on them |
| `types NAME TYPEWRITER from to text=N speed=1` | types real words with ten fingers, each on its own key |
| | A new `hold` of the same thing takes over from the one before it without letting go. Whoever trips takes along what they carry |
| `hand NAME left/right t x y z on= curl= point=` | a hand somewhere of its own, in their own space, +x is their left. `ax ay az` is where the fingers point, `px py pz` where the thumb points; the palm follows from the two. `of=THING`: all of this in that thing's own space, so that the hand leads a door by its knob |
| `claps NAME from to pace=.36` | both hands clap, no two claps quite alike |
| `part NAME SHOT who x= z= yaw= late=` | they do what a recorded person did |
| `crowd x0,z0 x1,z1 n yaw seed= does=1 rain=1 cheer= look=` | people in a row: standing, walking with `does=1`, under umbrellas with `rain=1`. Those who stand do so in twos and threes, each in their own way |

## What weight does

Falls are worked out beforehand (`node cast/falls.js`) and laid down wherever a film wants them.

| line | what it does |
| --- | --- |
| `fall NAME t x z yaw trip` with `spill t x z yaw` | runs, trips over a crate of mangoes at `t`, goes down. `spill ... from=T`: the mangoes are not there before `T` |
| `rolls NAME t x z KIND which=skid body= dents= from=` | a car from a crash, dents and all; `leans` is the lamp post it hit; `head=-8` leaves its lamps dead until second 8, when the engine catches |
| `breaks t WHAT x y z yaw= from=` | something brittle bursts there: `lamp` a headlamp's glass, forward and down; `globe` a street lamp's glass, from 7.6 m up; `plate` a plate that slips off a table 0.78 m high at `t` and breaks below. x y z is the ground under it. The pieces knock together and stay where they come to rest; `from=` goes on from a later moment |
| `pour t x z yaw from=` | a cupboard full of balls, out of a door and down its steps |
| `sparks t x,y,z vx,vy,vz`, `steam t x,y,z` | |
| `ball t x y z roll/fly/still/match` | the ball: rolled, thrown, lying, or as in the recorded attack |

## Animals, fire, swarms, ropes and lava

`films/wild.txt` shows each of them once.

| line | what it does |
| --- | --- |
| `beast NAME KIND x z yaw= size= seed= rider=WHO saddle=1 wet= mud=` | an animal: `leopard` (a cub) or `strider` (a tall one on two legs, with scales and feathers). `rider=` seats somebody of the film on it, hands on the bar and feet in the stirrups; they go where it goes and need no place of their own. `wet=` 0 to 1 draws its coat together into dark points (by itself when the hour is rain); `mud=` dirties its legs and belly |
| `pace NAME t speed` | how fast it goes at `t`, in metres a second, along the way it looks; between two of these it changes evenly. At the first one it is at `x z`. Its strides follow from the speed, from a walk to a gallop, and no foot slides. Without any it stands and breathes |
| `mood NAME t glad= afraid= cross= sad= asleep= yawn= doubt= turn= up= tilt= puff= jaw=` | its face, 0 to 1 each; `turn up tilt` of the head in radians, `puff` hair on end, `jaw` open |
| `fire t x,y,z wide= high= smoke= dark= until=` | lit at `t`, goes out at `until`; `wide` at the foot, `high` the flames, `smoke` how far up the smoke is seen, in metres. It lights the street, the people and the animals by itself. Eight at once at most |
| `swarm t x z yaw= wide= deep= many= long= fast= seed=` | centipedes: their front is at `x z` at `t`; `long` is one of them, `fast` metres a second |
| `swing WHO t x,y,z long= yaw= from=` | on a rope tied at `x,y,z`: lets go at `t` from `from` radians off the upright, and the weight does the rest. `long` is the rope down to the hands |
| `lava x wide= fast= open= bank= swing= shelf=` | with the set `lava`: black rock instead of a street, and a river of lava along z in it, its middle at `x` |

`cam ... on=` can ride with an animal or with whoever sits on it, and `look` can follow one.

## Camera and light

| line | what it does |
| --- | --- |
| `cam t ex,ey,ez ax,ay,az fov focus= lens= on=` | where from, where to; `on=` rides with a person, a car, or 99 for the ball |
| | Everybody has the light of the place where they stand; a lamp close by brightens them softly, so none burns out beside a dark road |
| `lamp until x y z r= g= b= reach= from= on=` | a lamp, `on=` a person or a car carries it |
| `key x y z tox toy toz r= g= b= much= reach= cone= from= until=` | a strong lamp that throws shadows |
| `air t dark= haze= flash=` | `dark` metres of street without current |

Two `cam` rows a hundredth of a second apart (`cam 2.99 ...`, `cam 3.0 ...`) make a cut inside a shot.

## Showing how it is made

| line | what it does |
| --- | --- |
| `shot ... layer=1` | only the bones of the people; `layer=2` the people in plain clay; without it, as they are |
| `cut SHOT seconds from=` | puts a shot of another film into this one, so many seconds of it (`presentation.txt` is made that way) |
| `shot N seconds ... from=3.5` | the film comes into this shot only at its second 3.5. Several shots of the same walk, one after another, then look like one, while what is drawn of the people changes |

## Heaps

`python3 cast/heap.py cx cz floor many reach seed [x,z,r ...]` lets balls fall and settle round somebody, and prints the rows for the film.
