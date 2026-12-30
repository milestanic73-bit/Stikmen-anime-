import set_s; from set_s import *
reset(700, 700, 16, fast=True, threads=2); ambient('#c8d4e0', .9); sun((-.4, -.6, .7), 3.2); box(4, .1, 4, (0, .5, 0), plain('bg', '#333b46', .8)); k = keys({}); k.scale = (1,) * 3; cam((0, -.30, -.014), (0, 0, -.014), 95); shot('../out/stills/keys.jpg')
