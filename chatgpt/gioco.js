// Happy Birthday<3  |  trasposizione di main.py, ottobre 2022
// I nomi brevi restano uguali nel debugger e nel QR. Il compilatore sostituisce
// le direttive @ e scarta le righe di commento, senza trasformare la logica.
document.title='Happy Birthday<3';
// Il canvas prende i gesti su tutto lo schermo. Il disegno resta in scala.
document.body.innerHTML='<canvas id=j width=900 height=400 style="position:fixed;inset:0;width:100%;height:100dvh;object-fit:contain;background:#000;touch-action:none">';

// Canvas di lavoro, largo come street.png. Alla fine lo restringiamo a 780.
with(j.getContext('2d')){
    R=(x,y,w,h,k='000')=>{fillStyle='#'+k;fillRect(x,y,w,h)};
    P=(d,k='000')=>{fillStyle='#'+k;fill(new Path2D(d))};
    // R riempie un rettangolo e P riempie un tracciato. La tavolozza usa
    // il formato RGB, RGBA o RRGGBB senza il carattere iniziale #.
    /*@scenario*/
    // G (città) e T (strada) sono due matrici di pixel calcolate una volta.
    G=getImageData(0,0,780,300);
    T=getImageData(0,300,900,100);
    j.width=780;
    /*@sprites*/
    /*@audio*/

    // O contiene coppie [ascissa, ordinata] del primo missile del gruppo.
    // randint comprende ENTRAMBI gli estremi. La seconda sagoma segue a +150,+25.
    D=n=>Math.random()*n|0;
    S=()=>O.push([800+D(151),150+D(51)]);
    // I inizializza la moto (x,y), lo scorrimento h e la lista O.
    I=()=>{
        x=1;y=250;h=0;O=[];S()
    };
    I();

    // Le frecce 37..40 e il trascinamento impostano gli stessi quattro tasti.
    // Il punto di appoggio del dito e' il centro del joystick, anche fuori dalla moto.
    // A produce il loop musicale una sola volta, dopo un gesto dell'utente.
    // Come in restart(), serve una nuova pressione di spazio per ripartire.
    // Anche senza Web Audio il primo gesto deve funzionare.
    onkeydown=e=>{self.AudioContext&&A();k[e.keyCode]=1;if(e.keyCode==32&&!e.repeat&&y>300)I()};
    onkeyup=e=>k[e.keyCode]=0;
    onpointerdown=e=>{l=e;if(y>300)I()};
    onpointermove=e=>{
        if(l){
            u=e.x-l.x;v=e.y-l.y;
            k[37]=u<-8;k[39]=u>8;k[38]=v<-8;k[40]=v>8
        }
    };
    onblur=onpointercancel=()=>{l=0;k=[]};
    onpointerup=()=>{onblur();self.AudioContext&&A()};
    onblur();

    // Un passo ogni 5 ms, indipendente dalla frequenza del display.
    // All'uscita dal bordo inferiore rimane visibile l'ultimo frame valido.
    // F riceve il tempo del browser. Al ritorno da una scheda sospesa il
    // recupero è limitato a 100 ms. Ogni direzione vale un pixel per passo.
    F=n=>{
        requestAnimationFrame(F);
        // Controlliamo il limite prima e dopo il movimento verticale.
        for(t=Math.max(t,n-100);t<n;t+=5)if(y<=300&&(y+=!!k[40]-!!k[38])<=300){
            x+=!!k[39]-!!k[37];
            // Posizioni 0, -3, ..., -120 e poi di nuovo 0. La decisione di
            // creare la prossima coppia precede il movimento delle sagome.
            h=h<-117?0:h-3;
            if(O.at(-1)[0]<150)S();
            for(o of O)o[0]-=3;
            // Anche il secondo missile, spostato di 150 e largo 80, è uscito.
            if(O[0][0]<-230)O.shift()
        }
        // In main.py ouch richiedeva insieme y > b-5 e y < b-15.
        // Non può intervenire. Si conserva il passaggio attraverso i missili.
        // B (moto) è coperta da T, K (torta) sta davanti a tutto.
        putImageData(G,0,0);
        for([a,b]of O)M(a,b),M(a+150,b+25);
        B(x,y);
        putImageData(T,h,300);
        K()
    };
    F(t=performance.now())
}
