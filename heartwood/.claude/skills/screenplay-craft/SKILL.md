---
name: screenplay-craft
description: Story craft for this project's short films and two-minute trailers. Use when writing, changing or reviewing a story, shot list, spoken line, voice direction, music note, camera move or slow-motion moment, above all in trailers/scripts.py. Gives where the turns fall in 120 seconds, how to plant and pay off an object, how to open and close, how to write lines that fit a cut, and a checklist to run before anything is recorded or drawn.
---

# Screenplay craft for two-minute trailers

Adapted from a study of the screenplays of 96 classic American films. The counts below come from that study and are judgement calls: use the rules as strong defaults, and break one only for a reason you can say. The timings, the camera and the sound sections are this project's own working rules, not findings of the study. Never quote the films' scripts.

A trailer is not a small film. It gives a whole beginning, most of a middle, and a question. It may keep back the ending, but it must never feel unfinished: the closing picture still has to answer the opening one.

## The seven rules

1. **End on the opening picture, changed.** The most reliable device in the study (about 73 of 96). Same place, prop or words, new meaning.
2. **Plant one plain object early, pay it off late.** It first appears in a beat that seems to be about something else, and it pays off as a thing we see, not a line that explains it.
3. **Show the want; do not say it.** Hands, props and choices. A narrator may set the world, but may not tell us what to feel.
4. **Give the lead one wordless action early** that shows who they are: she misses and draws again, he counts the coins twice.
5. **The middle turn cannot be undone.** A relationship, a standing or a piece of knowledge changes. It need not be a twist.
6. **Let the climax be a choice**, often a refusal: lowering the bow, staying in the car.
7. **Leave early.** One gesture after the climax, then the title. No line that explains the theme.

## Where the turns fall in 120 seconds

| Beat | Time | What it must do |
|---|---|---|
| World and its rule | 0-8 s | One wide picture; at most one narrator line |
| The lead, in one action | 8-20 s | No speech needed. Plant the object by about 35 s |
| The trouble arrives | 15-35 s | The one question of the trailer |
| No way back | 35-50 s | They go: into the trees, onto the plane, onto the road |
| Turn | 50-70 s | Something is now known, or someone has changed sides |
| Lowest point | 80-95 s | Quiet. A lighter beat just before it makes it land |
| Climax | 95-112 s | The choice. The planted object pays off here or in the last picture |
| Closing picture, title | 112-120 s | The opening, changed. Then out |

About 20 shots. Most last 5 to 7 seconds; quicker only inside action.

## Lines

- Ten to twelve lines, about a quarter to a third of the running time. Silence is part of the score.
- Median 8 words or fewer, none over 14. Two-word answers are the strongest thing in a trailer.
- Exposition hides in an argument, a radio call, a lesson, a price.
- Let a line come back changed, or in another mouth: the captain says nobody lets go, then the rookie holds out a hand.
- The lead often says least. Give rivals and side characters the best lines.
- Give each speaker one habit of speech. If two people's lines could be swapped, rewrite one.
- **Fit the cut.** When we see the speaker's mouth, the line starts and ends inside that shot. Only voices over the picture or over a radio may cross a cut.
- Never let two lines touch; leave at least 0.2 s.
- Every change of words is a new recording and new lip sync. Prefer a fix in the picture.

## Voice and music notes

- A voice note says who the person is, their state, and one way of speaking: "an exhausted doctor, whispering, relieved". It goes with the line as a direction, never inside the spoken words.
- The music note follows the table above: how it opens, when the pulse enters, where everything stops, how it ends. Name instruments and times, not other people's music.
- Put the silence just before the climax, and leave room under whispered lines.

## Pictures

- Every camera move answers a question: what does this person know now, or what do we know that they do not? Push in on a decision, pull back to show someone alone, follow to share the effort. No reason, no move.
- Slow motion only where time slows for the character: the look before a choice, the top of a leap. At most two moments in a trailer.
- Play one small framing twice with the opposite meaning: the empty stall, then the same view full of people.
- Keep the rival or the danger back: rumour, shadow, effect, then the thing itself.
- Hide the answer in plain sight in the first third.
- Violence is stronger as a sound, a face or a cut to black.

## People

- Competence and humour win an audience faster than pity. Hardship is shown through work, wit and care, never as spectacle.
- Places that are invented stay invented: no real nation, flag, brand, uniform or living person. No people are the enemy because of where they live.

## Before recording or drawing

Run `python trailers/check.py`, then answer yes, no or not needed, with the shot number. A "no" is a question for the writer, not a failure.

1. Do the first two shots show the world's rule, and the lead's nature without words?
2. Which object is planted, in which shot, and where does it pay off?
3. Does the closing picture answer the opening one?
4. Is the want seen rather than said?
5. What changes at the middle that cannot be undone?
6. Is the climax the lead's own choice?
7. Is there any line we could cut because the picture already says it?
8. Do speakers we can see stay inside their shots?
9. Does each camera move and each slow moment have a reason?
10. Is the title out within one beat of the closing picture?

Report each "no" with a one-line fix, the three changes worth most, and what already works so that it is kept.
