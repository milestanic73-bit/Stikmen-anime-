# sentence | loudness against a normal one
SCRIPT = [("This diver was looking for bodies.", 2.6), ("Then one... grabbed his hand.", 3.2),
 ("A hundred feet down, inside a sunken tugboat.", 0.), ("Twelve people on board... and after sixty hours, nobody expected a survivor.", -.6),
 ("It was the cook.", 1.), ("The only one of twelve who made it out.", .4), ("He'd been breathing from one pocket of air... in the dark.", -1.6),
 ("Down there, he made God a promise: Save me, and I'll never go back to the sea.", -0.8),
 ("Two years later... he became a diver.", 1.), ("And guess who handed him his diploma.", 1.5)]
SAME = {'60': 'sixty'}; RFILE = 'r2.wav'; RADIO, AFTER = [("There's", .16, .32), ('a', .40, .44), ('survivor!', .48, 1.36), ("He's", 1.64, 1.80), ('alive!', 1.84, 2.72)], ('survivor.', 0)
TAKE = 'n1'; TEMPO = 1.15
PAUSE = {('bodies.', 0): .14, ('one...', 0): .20, ('hand.', 0): .20, ('tugboat.', 0): .14, ('board...', 0): .12, ('hours,', 0): .08, ('survivor.', 0): .14, ('cook.', 0): .13, ('out.', 0): .20, ('air...', 0): .14, ('dark.', 0): .26, ('promise:', 0): .18, ('sea.', 0): .30, ('later...', 0): .16, ('diver.', 0): .22}
