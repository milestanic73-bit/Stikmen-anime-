# sentence | loudness against a normal one
SCRIPT = [("This air bubble kept a man alive for sixty hours.", 2.8), ("He was trapped in a sunken boat, a hundred feet down,", .4), ("and his own breath... was poisoning him.", .2),
 ("Every breath added carbon dioxide.", -.4), ("Too much... and you pass out.", -1.2), ("So how did he survive?", 1.),
 ("One: the ocean squeezed the air four times tighter.", .4), ("So a small bubble... held a lot of oxygen.", 0.), ("Two: the water soaked up carbon dioxide.", .4), ("Every splash... helped clean his air.", 0.),
 ("A physicist did the math.", 0.), ("Down there, a six-foot cube of air lasts one man about... sixty hours.", .5), ("How long would you last?", 1.2)]
SAME = {'60': 'sixty', '1': 'one', '2': 'two'}
TAKE = 'n2'; TEMPO = 1.15
PAUSE = {('hours.', 0): .20, ('down,', 0): .12, ('breath...', 0): .15, ('him.', 0): .20, ('dioxide.', 0): .14, ('much...', 0): .15, ('out.', 0): .20, ('survive?', 0): .28, ('One:', 0): .08, ('tighter.', 0): .14, ('bubble...', 0): .12, ('oxygen.', 0): .22, ('Two:', 0): .08, ('dioxide.', 1): .15, ('splash...', 0): .12, ('air.', 0): .22, ('math.', 0): .15, ('about...', 0): .17, ('hours.', 1): .24}
