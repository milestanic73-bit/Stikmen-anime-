# sentence | loudness against a normal one
SCRIPT = [("There's a man inside this whale's mouth.", 2.8), ("For the next thirty seconds.", 1.8),
 ("One shove... and everything goes black.", .4), ("His first thought?", 0.), ("Shark.", 1.4), ("But he feels around.", -.8), ("No teeth.", .4),
 ("It's a humpback.", .8), ("He got scooped up with breakfast.", .4), ("Good news: it can't swallow him.", .4), ("Its throat is about the size of a fist.", 0.),
 ("Bad news: he's stuck.", .4), ("Forty-five feet down.", -.4), ("He thinks about his two boys.", -1.6),
 ("Then he sees light.", .8), ("The whale shakes its head... and throws him out!", 2.4), ("Not one broken bone.", .4), ("And he'd already survived a plane crash.", .6), ("In that mouth... fight back, or play dead?", 1.2)]
TAKE = 'n1'; TEMPO = 1.10
RFILE = 'r1.wav'; RADIO, AFTER = [('This', .48, .72), ('is', .80, .88), ('it.', .96, 1.56), ("I'm", 1.92, 2.08), ('gonna', 2.16, 2.40), ('die.', 2.48, 3.18)], ('boys.', 0)
PAUSE = {('mouth.', 0): .15, ('seconds.', 0): .24, ('shove...', 0): .18, ('black.', 0): .34, ('thought?', 0): .13, ('Shark.', 0): .30, ('around.', 0): .15, ('teeth.', 0): .28, ('humpback.', 0): .14, ('breakfast.', 0): .26, ('news:', 0): .12, ('him.', 0): .14, ('fist.', 0): .26, ('news:', 1): .16, ('stuck.', 0): .15, ('down.', 0): .28, ('boys.', 0): .24, ('light.', 0): .20, ('head...', 0): .18, ('out!', 0): .62, ('bone.', 0): .16, ('crash.', 0): .30, ('mouth...', 0): .18, ('back,', 0): .12}
