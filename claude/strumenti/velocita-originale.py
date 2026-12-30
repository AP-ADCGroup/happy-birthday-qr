# Same loop as main.py (same calls, same order), hidden window + dummy audio, measures real frame rate
import os, sys, time, random
os.environ['SDL_AUDIODRIVER']='dummy'
import pygame
src=sys.argv[1]; secs=float(sys.argv[2]); os.chdir(src)
pygame.init(); pygame.mixer.init()
background=pygame.transform.scale(pygame.image.load('img/sfondo.png'),(1000,350))
bike=pygame.transform.flip(pygame.transform.scale(pygame.image.load('img/moto2.png'),(100,52)),False,False)
obstacle=pygame.transform.flip(pygame.transform.scale(pygame.image.load('img/obstacle.png'),(80,80)),False,False)
cake=pygame.transform.scale(pygame.image.load('img/cake.png'),(50,50)); street=pygame.image.load('img/street.png')
frame=pygame.display.set_mode((780,400),pygame.HIDDEN)
print('driver',pygame.display.get_driver())
class ob:
    def __init__(s): s.x=random.randint(800,950); s.y=random.randint(150,200)
    def scroll(s):
        s.x-=3; frame.blit(obstacle,(s.x,s.y)); frame.blit(obstacle,(s.x+150,s.y+25))
obs=[ob()]; sx=0; n=0; t0=time.perf_counter(); dt=[]; last=t0; work=0
while last-t0<secs:
    a=time.perf_counter()
    sx-=3
    if sx<-120: sx=0
    for e in pygame.event.get(): pass
    pygame.key.get_pressed()
    if obs[-1].x<150: obs.append(ob())
    frame.blit(background,(0,0))
    for o in obs: o.scroll()
    frame.blit(bike,(1,250)); frame.blit(street,(sx,300)); frame.blit(cake,(690,320))
    pygame.display.update(); work+=time.perf_counter()-a
    pygame.time.Clock().tick(200)
    now=time.perf_counter(); dt.append(now-last); last=now; n+=1
dt.sort(); print('frames',n,'fps',round(n/(last-t0),1),'work ms',round(work/n*1000,3),'median frame ms',round(dt[n//2]*1000,3),'p5',round(dt[n//20]*1000,3),'p95',round(dt[n*19//20]*1000,3),'obstacles spawned',len(obs))
