# sentence | loudness against a normal one
SCRIPT = [("America once dropped two nuclear bombs... on North Carolina.", 2.8), ("By accident.", 1.4), ("A bomber broke apart in midair.", .8),
 ("Each bomb: about two hundred fifty times Hiroshima.", .6), ("One came down on a parachute... arming itself on the way.", .4), ("Step... by step... by step.", -1.5),
 ("It got caught in a tree.", -.4), ("What kept it from going off?", .2), ("One switch.", 1.4), ("The other hit a field so hard, they never got it all out.", .8),
 ("Part of it is still down there.", 0.), ("Under a farm.", .8), ("Would you dig it up... or leave it alone?", 1.2)]
TAKE = 'n3'; TEMPO = 1.06
PAUSE = {('bombs...', 0): .16, ('Carolina.', 0): .22, ('accident.', 0): .24, ('midair.', 0): .32, ('bomb:', 0): .12, ('Hiroshima.', 0): .34, ('parachute...', 0): .14, ('way.', 0): .28, ('Step...', 0): .24, ('step...', 0): .24, ('step.', 0): .36,
         ('tree.', 0): .20, ('off?', 0): .24, ('switch.', 0): .42, ('hard,', 0): .08, ('out.', 0): .30, ('there.', 0): .18, ('farm.', 0): .34, ('up...', 0): .16}
E_ = "Each bomb: about two hundred fifty times Hiroshima."; WORD = {(w, E_): d for w, d in (('Each', -4.), ('bomb:', -4.), ('about', 1.5), ('two', 1.5), ('hundred', 1.5), ('fifty', 1.5), ('times', 1.5), ('Hiroshima.', 3.))}   # the number and the name carry the sentence
AT = {('step...', 0): 16.52, ('step.', 0): 17.68, ('way.', 0): 14.80, ('out.', 0): 26.32, ('up...', 0): 30.88}
