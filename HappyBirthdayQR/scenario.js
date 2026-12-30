// Citta' notturna. Le coordinate corrispondono alla parte visibile dello
// sfondo 1000 x 350, tagliato a destra e coperto dalla strada a y=300.
z=2022;
r=n=>(z=z*16807%2147483647)%n;
g=createLinearGradient(0,0,0,300);
g.addColorStop(0,'#252a36');
g.addColorStop(1,'#b899ab');
fillStyle=g;fillRect(0,0,780,300);
for([a,b,w]of [[0,27,45],[40,64,80],[0,143,90],[90,44,163],[350,75,140],[420,19,37],[252,35,108],[710,137,47],[485,22,119],[580,68,130],[330,145,38]]){
    R(a,b,w,300,'253450');
    for(i=b;i<280;i+=3){
        R(a,i,w,1,'345');
        for(u=a;u<a+w;u+=8)R(u,i,6,1,['567','278','ace','7cc','ff9'][r(5)]+r(9))
    }
    for(i=0;i<5;i++){
        R(a+r(w),b,4,270,'1257');
        R(a-3,b+3*i,w+9,2,i%2?'589':'234')
    }
}
// Pubblicita', riflessi e neon sull'acciaio.
shadowBlur=16;
L=(x,y,w,h,k='6df')=>{shadowColor='#'+k;R(x,y,w,h,k);R(x,y,w,h,'fff4')};
for(i=0;i<6;i++){
    L(486+8*i,26-i,1,170,'65f');
    L(0,149+i*4,85,1,i%2?'f49':'fc8');
    L(210,60+i*15,8,14,'92f');
    L(235,60+i*15,8,11,'c1f');
    L(330,145+6*i,36,3,'fe8');
    L(530,96+17*i,46,2,'a0f');
    L(622+i*8,90,3,155,i%2?'cdf':'a6f');
    L(108,183+i*5,83,2,'abc')
}
for(i=0;i<22;i++)L(210,163+i*3,62,1,'09f');
translate(0,120);
for(i=0;i<3;i++){
    P('M106 0 193 28V25L106 3M106 25 193 0V3L106 28','223');
    translate(0,29)
}
resetTransform();
L(437,21,3,192,'ffc');
L(584,149,40,19,'f0a');
L(540,171,45,46,'f5e');
L(718,140,9,92);
L(452,132,14,100,'9df');
P('M540 179Q550 160 580 178L566 213 550 204Z','fdf');
P('M540 176Q550 165 565 180Q545 191 540 176M568 180 581 174V181','f45');
for(i=0;i<1200;i++){
    a=326+r(415);b=137+r(123);
    if(b>208||a>620||a<485)L(a,b,r(18),r(3),['fef','afe','89f','6df'][r(4)])
}
L(100,48,150,1);
L(517,85,34,6,'fbf');
L(110,62,70,2);
L(268,50,5,69);
fillStyle='white';
font='bold 17px Arial';
scale(1.3,.65);fillText('softsys',89,101);fillText('PLUG',451,243,29);fillText('IN NOW',451,256,26);resetTransform();
P('M424 110 430 102H446L453 110 446 118H430ZM427 110 431 116H445L450 110 445 104H431','fff');
rotate(-1.57);fillText('DATA INC',-121,278);resetTransform();
shadowBlur=0;
// In primo piano edifici bassi, insegne e finestre.
for(i=0;i<210;i++){
    a=r(780);b=206+i/3+r(23)+(a>410?22:0)|0;
    R(a,b,45,30,'2238');
    for(u=0;u<30;u++)R(a+r(34),b+r(21),1+r(12),1,['6ff','fea','39f','fff'][r(4)]+r(9))
}
shadowBlur=12;
for(i=0;i<830;i++)L(86+r(660),213+r(62),r(9),r(3),['ff6','0ff','0af'][r(3)]);
shadowBlur=0;
scale(1,.43);
g=createRadialGradient(550,500,1,550,500,340);
g.addColorStop(0,'#ebeafe52');
g.addColorStop(1,'#acf0');
fillStyle=g;fillRect(0,0,780,700);resetTransform();
// Il manto stradale e' riutilizzato nei 41 fotogrammi dello scorrimento.
R(0,300,900,100,'c8c3c8');
R(0,359,564,3,'fd9');
for(i=0;i<8e4;i++)R(r(900),300+r(100),2,1.5,r(2)?'fff1':'4441');
