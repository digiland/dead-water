# Showing this to executives: fifteen minutes

**The one thing they should remember:** we wrote an engine, not a film. The same street can be played like a game and drawn like a film, and what we mend once is mended everywhere.

## The order

| Min | What they see | What you say |
| --- | --- | --- |
| 0:00 | Nothing first. Lights down, start the short film (1:45) without a word. | Nothing. It opens on a boy running into a wet street after his ball, and its first line is "There was no camera on this street." |
| 2:00 | Last picture stays: the title EXTRA TIME. | "Everything you saw comes out of one program we wrote ourselves. No game engine, no film camera." |
| 2:30 | **Live: the street.** `node play.js`. Walk with W A S D, lift a crate with E. | "This is not a video. I am walking him." Walk in front of a car and let it brake. Don't explain it, let them notice. |
| 4:30 | Tab: the scooter. Ride past the shop, brake. | "It leans before it turns. Nobody drew that." |
| 5:30 | Space stops time. F draws that moment at film quality. | "That is the same moment, at the quality of film. Played and filmed are one thing here." |
| 6:30 | **Change on the spot.** Open `films/presentation.txt` at `shot 1108`. Change `gold` to `rain` or `dawn`. Then show the pictures of shots 1108, 1109 and 1110, which you drew beforehand: the same street at three hours, one of them in the rain. | "The film is a text file. This word is the hour. This one is the rain." |
| 8:00 | One minute of EXTRA TIME: from 7:48, when he opens the door and every lost football comes down the steps, to 8:40. | "Same engine, same people, another story." |
| 9:30 | **What it can't do yet.** The typist and the close face in the short film, from 1:24 on. | Say it before they do; see below. |
| 11:00 | The ask, on one slide. | One sentence, one number, one date. Yours to fill in. |
| 12:00 | Questions. Leave the live street running behind you. | |

## If they ask

**Does it look like a big studio's game?** Not yet. Streets, weather, light and wide pictures of people come nearest. A face that fills the screen and fingers doing small work are where you still see it.

**What is ours, and what is not?** The engine, the sets, the clothes, the light and the stories are ours; about 45,000 lines, in the language Blood. The body movement starts from recordings that Carnegie Mellon University gives away for use, and the faces from a face model by the University of Southern California. Voices and music in these films were made with an outside speech and music service. Have the terms of all of these read before anything is sold.

**How long does a film take?** Two answers, so give both. Writing and changing a scene: minutes, because it is text. Drawing it at full quality: hours on a graphics card. Measure it on your own machine beforehand and say that number.

**What does it run on?** A Mac or a Linux machine with a graphics card. The live street runs in a browser.

**What would you use it for?** Pick one, before the meeting, that belongs to the people in the room. One good use beats a list of six.

## Before the meeting

1. `git pull`, then `GPU=1 ./make.sh presentation 4`. Watch the result once with sound, on the screen you will use.
2. Start `node play.js` on the machine you will bring. Look at the number in the corner: under about 20 pictures a second, open `http://localhost:8080/?w=640` instead. Press F once to see how long the good picture takes there.
3. Draw the three pictures for "change on the spot" beforehand. Never wait for a drawing in front of people.
4. Copy both videos onto the machine itself. No network is needed after that.
5. Press R once in the live street, so you know how to play it back if you walk him into a wall.

**If the live street fails:** say "I'll show you the recording" and play `out/presentation.mp4` from 0:47, where the recorded street is. Don't restart in front of them.

**If you have five minutes instead of fifteen:** the short film, one minute of walking him yourself, the ask.
