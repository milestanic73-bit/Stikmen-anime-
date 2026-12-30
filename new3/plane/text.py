# sentence | loudness against a normal one
SCRIPT = [("This man just parked a plane... outside a bar.", 2.8), ("New York City, three a.m.", 1.6),
 ("The story goes, Tommy Fitzpatrick had made a bet: New Jersey to Manhattan in fifteen minutes.", .4),
 ("He borrowed a plane.", .8), ("Without asking.", .2), ("No lights.", .4), ("No radio.", .4), ("Down between the buildings...", .8),
 ("He landed it just fine.", .6), ("The fine?", .2), ("A hundred bucks.", .4), ("Two years later, some guy at a bar didn't believe him.", .4),
 ("So he did it again!", 2.2), ("This time: six months in jail.", .8), ("Legend... or lunatic?", 1.4)]
TAKE = 'n1'; TEMPO = 1.05
PAUSE = {('plane...', 0): .12, ('bar.', 0): .20, ('a.m.', 0): .34, ('goes,', 0): .06, ('bet:', 0): .16, ('minutes.', 0): .30, ('plane.', 0): .15, ('asking.', 0): .30, ('lights.', 0): .15, ('radio.', 0): .18, ('buildings...', 0): .62,
         ('fine.', 0): .22, ('fine?', 0): .16, ('bucks.', 0): .34, ('later,', 0): .06, ('him.', 0): .20, ('again!', 0): .55, ('time:', 0): .16, ('jail.', 0): .32, ('Legend...', 0): .20}
AT = {('him.', 0): 24.99}
