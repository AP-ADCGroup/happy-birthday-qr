// Nel contesto Canvas 2D, con P per i tracciati SVG e R per i rettangoli.
// B(x,y), moto2.png -> 100 x 52. Il primo tratto percorre la sagoma.
// Le altre M disegnano i vuoti nei cerchi e nel cupolino, in senso inverso.
B=(x,y)=>{
    translate(x,y);
    P('M3 5 22 6V10L34 13H40Q46 2 66 9L76 0 91 14 93 20 89 20 90 22 85 24 92 25 92 27C113 38 90 63 73 47L70 41 69 34V46H44L30 45 35 41H31C25 58-2 54 0 34Q6 19 24 22L28 24H34V27L37 27 36 25 38 22 27 20 32 22 29 20ZM12 32 14 28Q5 31 7 36M14 28V30H20L19 28M6 38Q11 50 25 42L13 44M26 36 20 39 24 41M74 39Q80 51 90 46H82M90 29V32L97 41M73 7 80 13 77 8');
    setTransform()};

// M(x,y), obstacle.png -> 80 x 80. La punta staccata e l'area vuota sopra
// e sotto al missile sono intenzionali. (x,y) e' l'origine dell'intero PNG.
M=(x,y)=>{
    translate(x,y);
    P('M14 33C-5 35-5 45 14 47M17 33H39L51 22H53V33H64L69 26H77V36L80 37V43L77 44V53H69L64 47H53V58H51L39 47H17');
    setTransform()};

// K(), cake.png -> 50 x 50. Solo il contenuto entro il margine trasparente.
// I colori RGB vengono dai pixel opachi. L'indice i sale di 11 come la
// distanza fra le tre candele, la stessa delle tre colature di glassa.
K=()=>{
    translate(690,320);
    R(8,17,34,10);
    R(10,15,30,2);
    R(10,17,30,10,'d1a184');
    R(4,27,42,18);
    R(6,33,38,10,'ffcd69');
    R(6,29,38,2,'c68a65');
    for(i=13;i<40;i+=11){
        R(i-2,2,6,13);
        R(i-1,0,4,2);
        R(i,3,2,2,'ff9171');
        R(i,7,2,8,'ff7d97');
        R(i-3,30,8,7);
        R(i-2,37,6,2);
        R(i-2,29,6,4,'c68a65');
        R(i-1,29,4,8,'c68a65')
    }
    // Piatto.
    R(2,43,46,5);
    R(4,48,42,2);
    R(4,45,42,3,'cbf4fb');
    setTransform()};
