from road import *
def build():
    C = place('storm', wet=.9); T = pickup(); put(T, 0.); return dict(T=T, C=C)
def e01(c):   # Nineteen sixty-nine: the pickup comes round, low wheel view on wet asphalt
    T = c['T']; v = 9.5
    def pose(t): x = 6.5 - v * t; put(T, x, roll_=v * t, pitch=.006 * nz(t * 3), lean=.012 * nz(t * 2, 4), lift=.008 * nz(t * 6, 2))
    return dict(T=1.15, k=12, pose=pose, move=tparts(T), cam=lambda t: ((6.5 - v * t - 4.4 + 1.1 * t, .10 - .25 * t, .40), (6.5 - v * t - 1.2, .75, .66), 30, .02), stst=['off'])
def e02(c):   # wide: road, cliff and valley
    T = c['T']; v = 11.
    def pose(t): put(T, 9 - v * t, roll_=v * t)
    return dict(T=1.2, k=8, pose=pose, move=tparts(T), cam=cams(((-9.5, -2.2, 2.6), (3, 2.2, .9), 26), ((-8.0, -2.4, 2.9), (2, 2.4, .6), 26), 1.2, .02, 3), stst=['off'])
if __name__ == '__main__': main(dict(e01=e01, e02=e02), build)
