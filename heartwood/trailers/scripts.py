"""The five trailers, two minutes each: who says what and when, the pictures, and the music.

Each shot is (seconds, what we see). Each line is (when, who, how it is said, words)."""
TRAILERS = {
'heartwood': dict(title='HEARTWOOD', idea='Two hunters go after the last great stag of the forest, and find something they cannot shoot.',
  cast={'storyteller': 'Gacrux', 'her': 'Sulafat', 'him': 'Algenib'},
  shots=[(8, 'Dawn over the canopy; the bird crosses'), (6, 'The cabin in its clearing, smoke, first light'), (7, 'Outside the cabin she draws her bow; the arrow misses the target'), (6, 'He corrects her elbow'), (5, 'Her eye along the arrow; she looses; it strikes the middle'),
    (6, 'Night in the cabin: he lays his father\'s piece of antler on the table'), (6, 'They walk into the trees with bows'), (5, 'A huge hoofprint filling with rain'), (5, 'Frogs go quiet and leap'), (5, 'Her eyes: something moved'), (7, 'The storm front takes the forest'), (6, 'He runs'), (5, 'The boot in the puddle, slowed'),
    (5, 'He finds her in the rain'), (5, 'She has seen it, behind him'), (8, 'The stag steps out of the mist, antlers like living branches'), (6, 'Both bows drawn'), (6, 'The stag looks at her, very close'), (6, 'Slowly she lowers her bow; he lowers his'), (4, 'It is gone; leaves settle, and the bird of the first shot crosses the gap where its antlers were'), (3, 'Title')],
  lines=[(2.5, 'storyteller', 'An old storyteller by a fire, unhurried, mysterious, warm', 'They say every great tree keeps one secret in its heart.'),
    (17.5, 'him', 'An old hunter teaching, calm, dry, gravelly', 'Again. You are aiming at the target. Aim at the quiet.'),
    (30.0, 'her', 'A young hunter, pleased, breathing out', 'Like that?'), (31.0, 'him', 'An old hunter, a small warm laugh, gravelly', 'Like that.'),
    (33.0, 'him', 'An old hunter at night, low, haunted, gravelly', 'My father followed it for thirty years. He never drew his bow.'), (38.6, 'her', 'A young hunter, puzzled, serious', 'Why not?'),
    (50.5, 'storyteller', 'An old storyteller, hushed', 'When the frogs fall silent, it is near.'),
    (60.5, 'him', 'An old hunter, urgent, gravelly', 'That is no ordinary storm.'), (84.0, 'her', 'A young hunter, whispering, awestruck, barely breathing', 'Do not turn around.'),
    (96.0, 'him', 'An old hunter, whispering, tense, gravelly', 'You have the shot. Take it.'), (103.0, 'her', 'A young hunter, whispering, close to tears, tender', 'No. Look at it. Look.'),
    (110.0, 'him', 'An old hunter, whispering, moved, gravelly', 'Now you know why.')],
  music='Cinematic film trailer score, two minutes, instrumental, no vocals. Rainforest mystery. Begins with a lone wooden flute, soft harp and low cellos, warm and quiet for thirty seconds. Hand drums enter and build into a driving chase from one minute. At one minute twenty everything stops to a single held high string note, then a slow, tender, awe-filled string and choir-like pad swell, ending on one deep soft chord.'),
'ninja': dict(title='NINE BELLS', idea='A masked fighter trains for the one opponent nobody has beaten. We never learn who wins.',
  cast={'narrator': 'Charon', 'ninja': 'Enceladus', 'rival': 'Alnilam', 'master': 'Gacrux'},
  shots=[(7, 'A mountain temple in mist, a great bell'), (5, 'Only his eyes'), (6, 'Training at dawn: strikes against a wooden post'), (5, 'He falls on wet stone'), (5, 'The master looks down at him'), (6, 'Up again: kicks in the rain, slowed'), (6, 'Balancing on posts over water, cape in the wind'), (5, 'Hands binding with an old strip of red cloth'),
    (6, 'He runs across roofs at night'), (6, 'Lanterns go out one by one'), (6, 'The rival in red waits in the courtyard; a strip is torn from her sleeve'), (6, 'They circle'), (6, 'First exchange: fast blocks'), (6, 'High kick caught'), (6, 'A leap, slowed, cape open'), (6, 'Both thrown back; this time the ninja falls like water; both rise'), (6, 'Close: both breathing hard'), (6, 'They run at each other'), (6, 'Both in the air, slowed, about to strike'), (3, 'Black; one bell'), (6, 'Title')],
  lines=[(0.6, 'narrator', 'Deep film trailer narrator, slow, grave', 'Nine bells. Nine masters. Eight have fallen.'),
    (9.0, 'ninja', 'A masked fighter, very quiet, breathy, controlled', 'I am not here for revenge.'),
    (21.5, 'master', 'An old teacher, stern, dry, unhurried', 'You fall like a stone. Learn to fall like water.'), (28.3, 'ninja', 'A masked fighter, in pain, stubborn, breathy', 'Again.'),
    (34.2, 'master', 'An old teacher, quiet, serious', 'She has never lost. Do you understand? Never.'),
    (45.2, 'narrator', 'Deep film trailer narrator, building', 'One night. One courtyard. One bell left to ring.'),
    (57.2, 'rival', 'A calm, powerful fighter, amused, dangerous', 'You came alone. That was brave. Or it was very foolish.'), (65.0, 'ninja', 'A masked fighter, very quiet, cold', 'Ask me in the morning.'),
    (95.4, 'rival', 'A powerful fighter, out of breath, impressed', 'Who taught you to stand up?'), (97.9, 'ninja', 'A masked fighter, out of breath, quiet', 'You did.')],
  music='Cinematic martial arts film trailer score, two minutes, instrumental, no vocals. Opens with one huge temple bell and silence, then a breathy bamboo flute and deep slow drums. From thirty seconds a steady training rhythm of wooden percussion and plucked strings, growing. From one minute a fierce fight with fast war drums and low brass. At one minute fifty it cuts to total silence, then a single bell.'),
'city': dict(title='LAST LIGHT', idea='A courier has eleven minutes to cross the city with a case he was told not to ask about.',
  cast={'narrator': 'Algieba', 'driver': 'Fenrir', 'dispatch': 'Erinome', 'chief': 'Orus'},
  shots=[(7, 'The city at dusk from above, lights coming on'), (5, 'Rain on a windscreen, wipers'), (6, 'A small red car waits under a bridge'), (5, 'The driver looks at the case on the seat'), (5, 'Blue lights in the mirror'), (4, 'The wheels spin'), (6, 'The chase begins: down a wide avenue'), (6, 'Through traffic, low on the bumper'), (5, 'Inside the car: hands on the wheel'), (5, 'Police cars slide round a corner'),
    (6, 'A tunnel: lights streaking'), (5, 'The chief on the radio'), (6, 'A narrow market street, boxes flying'), (6, 'From above: three police cars close in'), (5, 'The driver sees the raised bridge'), (7, 'The jump, slowed'), (5, 'Landing, sparks'), (6, 'The police stop at the edge'), (7, 'The car stops at a hospital; the case is handed over'), (7, 'The driver does not run: hands on the wheel, sirens coming; above, one dark hospital window lights up'), (6, 'Title')],
  lines=[(0.5, 'narrator', 'Smooth film trailer narrator, cool, low', 'This city has four million doors. Tonight, only one of them matters.'),
    (12.5, 'dispatch', 'A radio dispatcher, tense, clipped', 'You have eleven minutes. Do not stop for anyone.'), (19.0, 'driver', 'A tired driver, dry humour', 'You said it was a simple job.'),
    (22.2, 'dispatch', 'A radio dispatcher, tense', 'I lied.'), (29.0, 'chief', 'A police chief on the radio, firm, urgent', 'All units. Red car, heading east. Close the bridges.'),
    (45.5, 'driver', 'A driver under pressure, shouting over the engine', 'Which way? Tell me which way!'), (61.5, 'chief', 'A police chief, suspicious, low', 'Nobody drives like that for money.'),
    (76.5, 'dispatch', 'A radio dispatcher, frightened', 'The bridge is up. You cannot make it.'), (79.8, 'driver', 'A driver, calm, deciding', 'Watch me.'),
    (103.0, 'driver', 'A driver, exhausted, gentle', 'Tell her the heart is here.'), (108.0, 'narrator', 'Smooth film trailer narrator, quiet, warm, almost smiling', 'Four million doors. One of them opened.')],
  music='Cinematic car chase film trailer score, two minutes, instrumental, no vocals. Dark synth pulse and distant piano in the rain for twenty five seconds, then a hard driving electronic beat with distorted bass and tense strings, faster and faster. At one minute twenty a breathless stop with one held note, then a huge hit. The last twenty five seconds are soft solo piano and warm strings, hopeful.'),
'desert': dict(title='SANDLIGHT', idea='A rescue crew flies into a storm to bring home people everyone else has given up on.',
  cast={'narrator': 'Rasalgethi', 'captain': 'Orus', 'rookie': 'Puck', 'pilot': 'Iapetus', 'doctor': 'Vindemiatrix'},
  shots=[(8, 'Endless dunes at sunrise, the shadow of a plane'), (6, 'The plane, low over the sand'), (6, 'Inside the hold: soldiers in two rows'), (5, 'A young soldier turns a photograph over: a woman in a white coat'), (6, 'The captain leans in'), (5, 'The cockpit; the horizon goes brown'), (7, 'A wall of sand a kilometre high'), (5, 'Red light in the hold; they stand'), (5, 'The plane shakes; hands on straps'), (6, 'The ramp opens on light'), (7, 'They jump, slowed'), (6, 'Parachutes over the dunes'),
    (6, 'Boots on sand, a line of figures on a ridge'), (6, 'An empty mud-brick village, a door moving'), (6, 'A lantern in a window'), (6, 'The doctor and the children in the cellar; hers is the face in the photograph'), (6, 'They run for the plane as the storm comes'), (6, 'The plane rolls, wheels in sand'), (6, 'The captain is the last, hand held out'), (3, 'Black'), (3, 'Title, over the dunes of the first shot; the shadow of the plane crosses, going home')],
  lines=[(1.0, 'narrator', 'Film trailer narrator, weathered, slow', 'Out here, the map ends where the wind begins.'),
    (15.0, 'rookie', 'A young soldier, nervous, trying to joke', 'Captain? Has anyone ever come back from there?'), (25.5, 'captain', 'A captain, steady, warm, tired', 'Nobody has ever gone to ask.'),
    (31.5, 'pilot', 'A pilot on the intercom, tense', 'That is not weather. That is a wall.'), (38.5, 'captain', 'A captain, over engine noise, firm', 'Forty people are under it. We go now.'),
    (48.5, 'pilot', 'A pilot on the intercom, shouting', 'Ten seconds! Good luck down there!'), (66.5, 'narrator', 'Film trailer narrator, quiet, tense', 'They were told there was no one left to save.'),
    (90.4, 'doctor', 'An exhausted doctor, whispering, relieved', 'We stopped counting the days. You are really here.'), (95.0, 'captain', 'A captain, gentle, urgent', 'Everyone holds a hand. Nobody lets go.'),
    (109.5, 'rookie', 'A young soldier, shouting, desperate', 'Captain! Take my hand!')],
  music='Cinematic rescue war film trailer score, two minutes, instrumental, no vocals. Begins with wide desert air, a low drone and a lonely plucked lute-like string. Steady military snare and low strings enter at twenty seconds. A rising storm of brass, drums and strings from forty seconds, a soaring open melody for the jump at one minute, quiet and fragile at one minute twenty, then a last desperate climb that cuts to silence at one minute fifty four.'),
'savannah': dict(title='MANGO SEASON', idea='A father and his son have one cart, one market day and one box of mangoes.',
  cast={'narrator': 'Sadaltager', 'father': 'Charon', 'son': 'Leda', 'seller': 'Algenib', 'customer': 'Sulafat'},
  shots=[(8, 'The savannah before sunrise, one tree, a small house'), (6, 'The father counts coins at a table by lamplight'), (5, 'The son is already dressed, waiting'), (6, 'They walk the red road with a handcart; giraffes far off'), (7, 'The fruit market wakes: colours, crates, awnings'), (6, 'The father bargains'), (5, 'The son smells a mango and nods'), (6, 'The crates are loaded on a small bus roof'), (6, 'The bus on the red road, dust, sunrise'), (6, 'Father and son on the back step, laughing'), (6, 'The bus breaks down; its little bulb horn drops in the dust and the son picks it up'), (6, 'They push the cart the rest of the way'),
    (6, 'They build the stall: poles, cloth, a painted sign'), (6, 'The son stacks mangoes in a pyramid'), (6, 'Nobody stops. Long shadows'), (6, 'Rain clouds; the father looks at the coins'), (6, 'One woman stops'), (6, 'She buys one mango; tastes it'), (5, 'A queue behind her'), (3, 'The son grins and squeezes the horn, now tied to the cart'), (3, 'Title')],
  lines=[(2.0, 'narrator', 'A grown man remembering his childhood, warm, light East African accent', 'My father owned one cart, one good shirt, and every sunrise.'),
    (14.5, 'son', 'A cheerful boy of ten, light East African accent', 'Papa, I am ready. I have been ready for an hour.'), (20.0, 'father', 'A warm father, tired, amused, East African accent', 'Then you can push.'),
    (32.0, 'seller', 'A market trader, booming, friendly, East African accent', 'For you, my friend, a special price!'), (35.45, 'father', 'A warm father, bargaining, amused, East African accent', 'Your special price is always higher.'),
    (55.3, 'father', 'A warm father, laughing, East African accent', 'One day we will have our own truck.'), (58.2, 'son', 'A cheerful boy of ten, teasing, East African accent', 'With a horn?'), (59.5, 'father', 'A warm father, very serious but joking, East African accent', 'With two horns.'),
    (87.0, 'son', 'A boy of ten, small voice, worried, East African accent', 'Papa, what if nobody comes?'), (92.0, 'father', 'A father, quiet, steady, loving, East African accent', 'Then we eat mangoes, and we come back tomorrow.'),
    (99.5, 'customer', 'A kind woman, curious, East African accent', 'How much for just one?'), (104.5, 'customer', 'A delighted woman, mouth half full, East African accent', 'Oh. Oh, that is the sun itself.')],
  music='Warm uplifting film trailer score, two minutes, instrumental, no vocals. African savannah sunrise. Begins with solo thumb piano and soft humming strings, then acoustic guitar in a gentle East African fingerpicked style, light hand percussion and shakers, growing joyful by forty five seconds. At one minute twenty it becomes sparse and worried with only thumb piano, then blooms into a full, joyful band with strings for the last thirty seconds.'),
}
# The number of each trailer's first shot.
FIRST = {'city': 300, 'desert': 400, 'savannah': 500, 'ninja': 600, 'heartwood': 700}


def places(name):
    """(line, who, shot, seconds into the shot, words) for every line."""
    v = TRAILERS[name]; at, cuts = 0, []
    for q, _ in v['shots']: cuts.append((at, at + q)); at += q
    for i, (t, who, _, text) in enumerate(v['lines']):
        n = next(j for j, (a, b) in enumerate(cuts) if a <= t < b)
        yield i, who, FIRST[name] + n, round(t - cuts[n][0], 2), text


if __name__ == '__main__':
    for k, v in TRAILERS.items():
        at, cuts = 0, []
        for s, _ in v['shots']: cuts.append(at); at += s
        print(k, 'length', at, 'shots', len(v['shots']), 'lines', len(v['lines']))
