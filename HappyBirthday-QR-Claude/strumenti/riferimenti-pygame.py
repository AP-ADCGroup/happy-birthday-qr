# Reference frames rendered with the real pygame 2.1.2 (same calls as main.py)
import os, sys
os.environ['SDL_VIDEODRIVER']='dummy'; os.environ['SDL_AUDIODRIVER']='dummy'
import pygame, numpy as np
src, out = sys.argv[1], sys.argv[2]
pygame.init()
L=lambda n: pygame.image.load(os.path.join(src,'img',n))
b1=L('sfondo.png'); bg=pygame.transform.scale(b1,(1000,350))
bike1=L('moto2.png'); bike=pygame.transform.flip(pygame.transform.scale(bike1,(100,52)),False,False)
o1=L('obstacle.png'); ob=pygame.transform.flip(pygame.transform.scale(o1,(80,80)),False,False)
c1=L('cake.png'); cake=pygame.transform.scale(c1,(50,50))
street=L('street.png')
for n,s in dict(sfondo=b1,moto=bike1,ob=o1,cake=c1,street=street).items():
    print(n, s.get_size(), 'bits',s.get_bitsize(),'flags',hex(s.get_flags()),'masks',s.get_masks(),'alpha',s.get_alpha(),'colorkey',s.get_colorkey())
frame=pygame.display.set_mode((780,400))
print('display', frame.get_bitsize(), frame.get_masks())
for n,s in dict(bg=bg,bike=bike,ob=ob,cake=cake,street=street).items():
    pygame.image.save(s, os.path.join(out,n+'.png'))
def draw(bikex,bikey,streetx,obs,name):
    frame.fill((0,0,0))
    frame.blit(bg,(0,0))
    for x,y in obs:
        frame.blit(ob,(x,y)); frame.blit(ob,(x+150,y+25))
    frame.blit(bike,(bikex,bikey)); frame.blit(street,(streetx,300)); frame.blit(cake,(690,320))
    pygame.image.save(frame, os.path.join(out,name+'.png'))
draw(1,250,0,[],'frame_empty')
draw(1,250,-3,[(500,175)],'frame_ob')
draw(120,190,-60,[(430,160)],'frame_play')
