# sentence | loudness against a normal one
SCRIPT = [("This rapper melted off his ankle monitor... and got five years in prison.", 2.8), ("The reason, his lawyer says, wasn't even born yet.", 1.0),
 ("December 2020.", .6), ("Foogiano, signed to Gucci Mane, tops a Billboard chart.", .8), ("Same month... a gun arrest.", 1.0),
 ("He makes bond.", .2), ("The rules?", .6), ("Stay in Georgia.", -.2), ("Keep the monitor on.", .0), ("Keep it charged.", .8),
 ("First night... he doesn't charge it.", -1.4), ("His dot disappears.", -2.8), ("Hours later, it's back online... screaming.", .6),
 ("A lot of these straps hide a beam of light.", -.4), ("Break it, and the box grabs your location, pings a cell tower... and snitches.", 1.0),
 ("Cops follow the signal to the side of a highway.", 1.4), ("The straps are melted.", .0), ("He's gone.", -2.6),
 ("Where is he?", .8), ("Online.", 1.0), ("Posting.", 1.0), ("Days after getting out, he drops a music video... called \"First Day Out.\"", .8),
 ("December.", -.6), ("January.", -.6), ("February.", -.6), ("March eleventh.", 1.0), ("U.S. Marshals find him... in Memphis.", 1.6),
 ("So why run?", -1.4), ("The baby was due right around then.", -2.4), ("His lawyer said he ran... to see his son born.", -2.4),
 ("One night on his ankle.", -1.4), ("Five years behind bars.", 1.4), ("Was that love?", -1.2), ("Or just reckless?", 1.2)]
# n10 = the best sentences of three takes of one reading (vo: mixtake), chosen by ear of a second model and by level
TAKE = 'n10'; TEMPO = 1.115; RDB = 0.; RFILE = 'r6.wav'; RCUT = (.84, 1.27); FL = {}
SLOW = {"The baby was due right around then.": 1.04, "His lawyer said he ran... to see his son born.": 1.02, "Five years behind bars.": 1.05, "Was that love?": 1.03, "Or just reckless?": 1.03}
WORD = {}
# the operator on the screen is a woman: Matilda speaks (r6.wav, words levelled)
RADIO, AFTER = [('Strap', .03, .38), ('tamper.', .41, .84), ('Notify', 1.26, 1.57), ('his', 1.62, 1.76), ('officer.', 1.83, 2.32)], ('snitches.', 0)
# the audible hole after each word, seconds of the finished voice (tools/gaps.py sets PAUSE so that they come out)
HOLE = {('monitor...', 0): .22, ('prison.', 0): .34, ('yet.', 0): .38, ('2020.', 0): .24, ('chart.', 0): .26, ('month...', 0): .22, ('arrest.', 0): .28, ('bond.', 0): .24, ('rules?', 0): .22, ('Georgia.', 0): .18, ('on.', 0): .18, ('charged.', 0): .34,
        ('night...', 0): .30, ('it.', 0): .26, ('disappears.', 0): .42, ('online...', 0): .26, ('screaming.', 0): .34, ('light.', 0): .26, ('snitches.', 0): .30, ('highway.', 0): .26, ('melted.', 0): .62, ('gone.', 0): .54, ('he?', 0): .28, ('Online.', 0): .22, ('Posting.', 0): .28,
        ('video...', 0): .20, ('Out."', 0): .40, ('December.', 0): .40, ('January.', 0): .40, ('February.', 0): .44, ('eleventh.', 0): .26, ('Memphis.', 0): .96, ('run?', 0): .36, ('then.', 0): .30, ('born.', 0): .52, ('ankle.', 0): .30, ('bars.', 0): .50, ('love?', 0): .30}
PAUSE = {('monitor...', 0): 0.089, ('prison.', 0): 0.234, ('yet.', 0): 0.339, ('2020.', 0): 0.029, ('chart.', 0): 0.229, ('month...', 0): 0.169, ('arrest.', 0): 0.229, ('bond.', 0): 0.249, ('rules?', 0): 0.197, ('Georgia.', 0): 0.076, ('on.', 0): 0.121, ('charged.', 0): 0.304, ('night...', 0): 0.164, ('it.', 0): 0.199, ('disappears.', 0): 0.389, ('online...', 0): 0.209, ('screaming.', 0): 0.194, ('light.', 0): 0.229, ('snitches.', 0): 0.279, ('highway.', 0): 0.219, ('melted.', 0): 0.578, ('gone.', 0): 0.519, ('he?', 0): 0.259, ('Online.', 0): 0.219, ('Posting.', 0): 0.259, ('video...', 0): 0.151, ('Out."', 0): 0.394, ('December.', 0): 0.309, ('January.', 0): 0.249, ('February.', 0): 0.389, ('eleventh.', 0): 0.164, ('Memphis.', 0): 0.945, ('run?', 0): 0.314, ('then.', 0): 0.209, ('born.', 0): 0.516, ('ankle.', 0): 0.204, ('bars.', 0): 0.454, ('love?', 0): 0.199}
AT = {}
TRIM = []
GAP_R0 = .10; RGAP = .14; GAP_R = .20
