"""EXTRA TIME, ten minutes, one evening on one street: what we see, who says what and how, and the music.

Each shot is (seconds, what we see, [(seconds into the shot, who, how it is said, words) ...])."""
BOY, DAD = 'A cheerful, quick boy of ten, light East African accent', 'A warm father, dry humour, East African accent'
FAN = 'A street football commentator with a tin funnel, booming, joyful, rolling his words, East African accent'
RED, BLUE = 'A sturdy amateur footballer, out of breath, friendly', 'A quick, proud woman footballer, out of breath'
MAN = 'A tired official from the city, polite, formal, hiding a feeling'
NINE = 'A sharp old woman who lives alone, dry, precise, amused underneath'
VAN, CAFE, DOC = 'A tired delivery driver, dry humour', 'A lively cafe owner, quick, teasing', 'A calm doctor, brisk and kind'
ACTS = [
('THE LAST MATCH', [
  (9, 'Dusk over the city; the low sun leaves the high windows, lamps come on street by street, a bird crosses', [(2.6, 'fan', FAN, 'Good evening, good evening, and welcome to the only match that matters!')]),
  (8, 'The corner pitch from above, squeezed between tall houses, four lamps on poles; red plays blue', [(1.0, 'fan', FAN, 'Red, two. Blue, two. Ten minutes to play!')]),
  (7, 'At the height of the ball: quick feet, dust, a pass, a tackle; a player goes over and rolls', []),
  (6, 'The commentator on a box, one hand on his hat, shouting through a tin funnel', [(1.0, 'fan', FAN + ', delighted', 'He has gone down like a wardrobe!')]),
  (6, 'Daniel sits on a mango crate by the line. His shoes swing; they do not reach the ground', []),
  (7, 'The ball runs out to him. He hops down, sends it back, perfectly, and climbs up again', []),
  (6, 'Daniel, and his father behind him at the fruit stall, laying mangoes one on another', [(1.2, 'boy', BOY + ', hopeful', 'Papa, they are one player short.')]),
  (8, 'The father does not look up from his mangoes', [(1.2, 'dad', DAD, 'When your feet reach the ground from that crate, you play.')]),
  (5, 'Daniel points his toes. A hand\'s breadth of air', []),
  (9, 'The two of them', [(0.8, 'boy', BOY + ', bargaining', 'What if I find a smaller crate?'), (4.2, 'dad', DAD + ', trying not to laugh', 'Then I will find a taller one.')]),
  (7, 'A man in a city coat walks along the line with a roll of paper. The game slows round him', []),
  (6, 'His hands smooth a notice onto the wall, corner by corner', []),
  (6, 'The blue captain reads it', [(1.6, 'blue', BLUE + ', reading, disbelief', 'Closed. From tomorrow.')]),
  (10, 'The man and the red captain', [(0.8, 'man', MAN, 'The fence goes up at dawn. I only bring the paper.'), (5.4, 'red', RED + ', hurt', 'We have played here for thirty years.')]),
  (6, 'The man looks at the pitch a moment too long', [(2.6, 'man', MAN + ', very quietly', 'I know.')]),
  (7, 'The commentator lowers the funnel, then lifts it again', [(1.6, 'fan', FAN + ', quiet now, moved', 'My friends. This is the last match.')])]),
('OVER THE WALL', [
  (6, 'The blue captain puts her foot on the ball', [(1.4, 'blue', BLUE + ', determined', 'Then we had better finish it.')]),
  (8, 'The game again, faster: a run down the side, a cross', []),
  (5, 'Slowed: the red captain meets it in the air', []),
  (7, 'The ball climbs past the lamps, turning', [(1.0, 'fan', FAN + ', rising, then falling', 'Up! And up! And up! And, oh no.')]),
  (5, 'Every head follows it over the wall. Nobody moves', []),
  (5, 'The commentator, almost without a voice', [(1.4, 'fan', FAN + ', whispering in dread', 'Oh no. House number nine.')]),
  (8, 'A narrow house, one lit window, the shadow of somebody typing', [(2.2, 'red', RED + ', hushed', 'Nobody gets a ball back from that house.')]),
  (6, 'Through the gate Daniel sees it strike her window box and bounce on, down the steps', []),
  (5, 'He drops from the crate; both shoes land in the dust', [(1.4, 'boy', BOY + ', shouting, running', 'I will get it!')]),
  (5, 'His father, a mango in each hand', [(0.8, 'dad', DAD + ', calling after him', 'Daniel! Look both ways!')]),
  (7, 'The commentator to everyone left standing', [(1.0, 'fan', FAN, 'Seven minutes left, my friends! Seven minutes, and no ball!')])]),
('DOWNHILL', [
  (7, 'The evening street, full of people: the ball runs between their legs, and they step out of its way', []),
  (6, 'Daniel after it, low and quick, round one, under the arm of another', []),
  (5, 'A cafe table: coffee is poured, a hand closes round the mug', []),
  (5, 'The ball strikes the table leg; the mug goes over the edge; a hand catches it', []),
  (8, 'Daniel skids to a stop', [(0.8, 'cafe', CAFE + ', scolding, impressed', 'Somebody nearly lost a cup!'), (4.0, 'boy', BOY + ', out of breath', 'Sorry! Which way did it go?')]),
  (5, 'She points without looking up from her phone; her thumb never stops', [(0.9, 'cafe', CAFE + ', laughing', 'It is a ball. Downhill!')]),
  (6, 'A porter with a crate up to his nose; the ball meets his foot; he goes down properly', []),
  (6, 'Mangoes by the dozen roll down the hill, and one ball among them', []),
  (7, 'Daniel dives, comes up with something round, and looks at it', [(3.6, 'boy', BOY + ', disappointed', 'Not you.')]),
  (6, 'Number nine from inside: old hands on the keys; they stop; somebody looks at the broken window box', []),
  (6, 'Cars at a red light. The ball rolls under one, and under the next', []),
  (8, 'Inside a van: hands on the wheel, the first drops on the glass', [(2.6, 'van', VAN + ', to himself', 'One last parcel. Then home.')]),
  (6, 'Rain takes the street; every lamp doubles on the road', []),
  (7, 'The ball lies still in the middle of the road. Daniel at the kerb looks left', []),
  (4, 'He does not look right. He steps out', []),
  (5, 'Slowed: the driver sees him; both hands turn the wheel', []),
  (6, 'The van slides, misses him, takes a parked car and the lamp post', []),
  (6, 'Slowed: glass in the rain, the post leaning, one long spark', []),
  (8, 'From above: the lamps go out one after another, up the hill, as far as the pitch', []),
  (6, 'Darkness and rain', [(2.2, 'fan', FAN + ', no funnel, frightened, gentle', 'My friends. Stay where you are.')])]),
('BOTH WAYS', [
  (7, 'One headlight through the rain. Daniel sits on the road, whole', []),
  (5, 'Under the front wheel, the ball, flat', []),
  (8, 'The driver climbs out holding on to the door', [(1.8, 'van', VAN + ', shaken, afraid of the answer', 'Did I touch you? Are you hurt?'), (6.0, 'boy', BOY + ', very small voice', 'No.')]),
  (5, 'The driver\'s legs give; the step of the van takes the weight', []),
  (7, 'A doctor kneels in the wet, one finger up', [(1.0, 'doc', DOC, 'Follow my finger. Good. Now breathe.')]),
  (8, 'The driver, staring at the road', [(1.6, 'van', VAN + ', shaken, slow', 'There was a ball. And then there was a boy.')]),
  (8, 'Umbrellas gather. The man in the city coat pushes through with a torch', [(1.0, 'cafe', CAFE + ', worried', 'Whose ball is that?'), (4.0, 'man', MAN + ', stern', 'Somebody will have to answer for this.')]),
  (8, 'Daniel has slipped back between two parked cars. Behind him an alley runs home, dark and open', []),
  (5, 'His hands round the flat ball', []),
  (11, 'He steps into the light', [(3.0, 'boy', BOY + ', frightened, honest', 'It is mine. I looked left. I did not look right.')]),
  (10, 'The driver and the boy', [(1.4, 'van', VAN + ', gently', 'You could have run away.'), (5.4, 'boy', BOY + ', miserable, honest', 'I was running. That was the trouble.')]),
  (5, 'The driver laughs, and holds a sore rib', []),
  (11, 'The father comes through the umbrellas, stops, looks him over from top to toe, and kneels to hold him', [(6.0, 'dad', DAD + ', whispering, close to tears', 'Both ways. I said both ways.')]),
  (9, 'The father to the driver, over the boy\'s shoulder', [(1.0, 'dad', DAD + ', formal, ashamed, dignified', 'I have one fruit cart. It will take time. But I will pay.')]),
  (7, 'The driver', [(1.4, 'van', VAN + ', kind', 'Start with a mango. Then we will see.')]),
  (9, 'The dark pitch in the rain; the players sit where they stood', [(3.4, 'fan', FAN + ', flat, sad, no funnel', 'Two, two. It finishes two, two.')])]),
('NUMBER NINE', [
  (8, 'Daniel alone at the narrow door with the flat ball. He lifts his hand, lowers it, and knocks', []),
  (5, 'Inside, the typing stops', []),
  (8, 'The door opens on warm light', [(2.4, 'nine', NINE, 'Well? They usually stand outside and shout.')]),
  (8, 'Daniel, dripping', [(1.0, 'boy', BOY + ', polite, nervous', 'I came to say sorry. About your window box.')]),
  (8, 'She looks at him for a long time', [(3.4, 'nine', NINE + ', surprised, softer', 'Thirty years. You are the first to knock.')]),
  (5, 'She opens the cupboard under the stairs', []),
  (9, 'Balls: brown, white, striped, patched, by the dozen, bouncing past her, past him, down the steps and into the street', []),
  (10, 'Daniel up to his knees in them', [(1.6, 'boy', BOY + ', astonished, laughing', 'You kept them? All of them?'), (5.4, 'nine', NINE + ', a small smile', 'They are not mine. Nobody came for them.')]),
  (8, 'One old brown ball rolls against the shoes of the man in the city coat', [(3.4, 'nine', NINE + ', quiet, exact', 'That one is yours, Peter. You were ten.')]),
  (10, 'He turns it in his hands until he finds his own name in a child\'s letters', [(3.4, 'man', MAN + ', his voice breaking, barely believing', 'I thought it was gone.'), (6.6, 'nine', NINE + ', quiet, exact', 'You never knocked.')]),
  (11, 'Daniel and the driver by the dented van. The driver turns the key; it coughs and catches; its one headlight comes on', [(0.8, 'boy', BOY + ', soft, hopeful, hinting', 'They never finished. There is no light.'), (6.2, 'van', VAN + ', grinning, starting to enjoy this', 'So. Where is this pitch of yours?')]),
  (10, 'The cafe owner under her awning, her face lit by her phone: both thumbs write, she sends it, then puts the phone to her ear', [(5.2, 'cafe', CAFE + ', on the telephone, quick, conspiring, no is not an answer', 'Bring the car. Yes, now! And tell everyone.')])]),
('EXTRA TIME', [
  (10, 'One after another cars turn their lights onto the pitch; the wet ground shines, the shadows are as long as houses. The man takes his notice off the wall', [(4.6, 'man', MAN + ', quietly, deciding as he speaks', 'There will be no fence. I will answer for it.')]),
  (8, 'The commentator climbs his box, wipes the funnel, and fills his chest', [(2.6, 'fan', FAN + ', triumphant', 'My friends, we have light! We have extra time!')]),
  (6, 'The blue captain counts, and stops at Daniel', [(1.4, 'blue', BLUE + ', a sly smile', 'We are still one short.')]),
  (6, 'Everyone looks at Daniel, back on his crate. His shoes swing in the air', []),
  (11, 'His father lifts him off, turns the crate on its flat side, and sets him down again. Both shoes stand on the ground', [(6.2, 'dad', DAD + ', solemn, joking, proud', 'Look at that. They reach.')]),
  (6, 'The man hangs his city coat on the post and stands in goal in his shirtsleeves', [(1.0, 'fan', FAN + ', gleeful, rolling it out', 'And in goal, without his coat: Peter!')]),
  (9, 'The game: big players, and a small one going between them', [(3.0, 'fan', FAN + ', faster and faster', 'And here comes the little one! Look at him go!')]),
  (5, 'Slowed: the ball drops through the light; he watches it all the way', []),
  (7, 'It beats the keeper, rings on the bar, climbs, and goes over the wall', []),
  (6, 'Silence. Every head turns to one lit window', []),
  (7, 'The window opens. The ball comes flying back', [(2.4, 'nine', NINE + ', shouting from a window, gleeful', 'Well? Play on!')]),
  (11, 'The street roars. His father has him up on his shoulders', [(3.4, 'dad', DAD + ', laughing, shouting over a crowd', 'Your feet are off the ground again!'), (7.4, 'boy', BOY + ', laughing, blissful', 'I know, Papa!')]),
  (12, 'Dawn. The pitch is empty and full of sky. The notice, folded small, keeps a mug from rocking; the man sleeps under his city coat on the crate with a brown ball in his arms. The bird of the first picture crosses', []),
  (6, 'Title', [])])]
SHOTS = [s for _, a in ACTS for s in a]
CAST = {'fan': 'Algenib', 'boy': 'Leda', 'dad': 'Charon', 'man': 'Orus', 'red': 'Iapetus', 'blue': 'Erinome', 'nine': 'Gacrux', 'van': 'Fenrir', 'cafe': 'Sulafat', 'doc': 'Vindemiatrix'}


def lines():
    at, out = 0, []
    for secs, _, said in SHOTS:
        out += [(round(at + t, 2), who, how, text) for t, who, how, text in said]
        at += secs
    return out


# Voices for the crowd, laid over one another in the mix.
CROWD = [(who, how, text) for text, how, some in [
  ('Oh no!', 'Shouting from the side of a street football pitch, dismayed', ('fan', 'red', 'blue', 'cafe')), ('Yes! Yes!', 'Cheering wildly at a street football match', ('red', 'blue', 'van', 'cafe', 'doc')),
  ('Pass it! Pass it!', 'Shouting across a football pitch, out of breath', ('red', 'blue')), ('Over here!', 'Calling for the ball in a street football match', ('red', 'blue')),
  ('Come on, little one!', 'Shouting encouragement to a child from the side of a pitch', ('dad', 'van', 'doc', 'cafe')), ('Is anybody hurt?', 'Calling out across a dark wet street, worried', ('cafe', 'red')),
  ('Ha ha ha ha!', 'Laughing out loud, warm and natural, no words', ('boy', 'dad', 'van', 'nine', 'fan'))] for who in some]
A = 'instrumental, no vocals, film score for a warm ten minute story about street football. '
MUSIC = {
 '1-the-last-match': A + 'Two minutes. Playful, bright evening: plucked upright bass, hand claps, thumb piano, a muted trumpet, light hand percussion. After one minute twenty the clapping stops and a lone trumpet and soft strings turn wistful.',
 '2-over-the-wall': A + 'One minute. Light and sneaky: pizzicato strings and hand drums build quickly to a comic stop after thirty seconds, two seconds of silence, then a ticking woodblock and a rising bass line that sets off running.',
 '3-downhill': A + 'Two minutes. A breathless, funny chase downhill: fast hand drums, clapping, bouncing upright bass, staccato strings, cheeky trumpet. At one minute twenty rain and unease, the drums thin out, one string note tightens and tightens, then one great low hit and silence.',
 '4-both-ways': A + 'Two minutes. Very quiet and close: solo felt piano, a single cello, long silences, honest and afraid at first, slowly turning tender. No drums.',
 '5-number-nine': A + 'One and a half minutes. Curious and gentle: clarinet, celesta and plucked strings, a waltz that grows warmer, a tumbling joyful passage at forty five seconds, then a moment of deep feeling with strings.',
 '6-extra-time': A + 'One minute forty. Triumph from small beginnings: one hand clap, then many, thumb piano, bass, drums, full brass and strings, joyful street band. At fifty seconds everything stops for four seconds, then the band bursts back bigger. The last twenty five seconds are a calm dawn with solo thumb piano and one trumpet.'}
if __name__ == '__main__':
    at = 0
    for name, a in ACTS:
        print(f'{at:4d}  {name}: {sum(s[0] for s in a)} s, {len(a)} shots'); at += sum(s[0] for s in a)
    print(at, 's,', len(SHOTS), 'shots,', len(lines()), 'lines')
