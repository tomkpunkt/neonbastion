 // D-Moll, Marsch. Bassnote gefolgt von vier Flächenstimmen (tiefe Streicher).
 const chords={
  d:[26,45,50,53,57],b:[22,46,50,53,58],f:[29,45,48,53,57],c:[24,43,48,52,55],
  g:[31,43,50,55,58],a:[33,45,49,52,57]
 };
 const changes=['dbfcdbga','dbfcgbaa','bfcdbfga','gbdagbaa'];
 // Eigenes Hornthema. Position in Sechzehnteln, Tonhöhe, Länge.
 const hook=[
  [[0,62,6],[8,65,4],[12,69,4]], [[0,70,8],[10,69,3],[13,65,3]],
  [[0,69,6],[8,72,8]], [[0,67,10],[12,64,4]],
  [[0,62,4],[4,65,4],[8,69,4],[12,74,4]], [[0,74,8],[8,70,8]],
  [[0,70,4],[4,69,4],[8,67,8]], [[0,69,12]]
 ];
 const answer=[
  [[0,65,8],[8,70,8]], [[0,69,8],[10,65,6]],
  [[0,67,6],[8,64,4],[12,67,4]], [[0,69,12]],
  [[0,70,6],[8,74,8]], [[0,72,10],[12,69,4]],
  [[0,70,8],[8,67,8]], [[0,64,6],[8,69,8]]
 ];
 function harmony(ch,t,quiet,boss){
  for(let i=1;i<ch.length;i++){
   const n=ch[i],width=i%2?.7:.5;
   for(const side of [-1,1]){
    voice('velvet',pads,n,t+rand()*.03,tick*15.3,quiet?.06:.05,side*width,
     .3+rand()*.15,.9,quiet?520:820,quiet?900:1500,side*(3+rand()*4));
   }
  }
  voice('velvet',pads,ch[0]+12,t,14*tick,quiet?.09:.07,0,.3,1.2,380,240);
  if(boss)for(const d of [-8,6])voice('drive',pads,ch[0]+12,t,tick*12,.07,d/25,.2,.8,1100,300,d);
 }
 function melody(ch,bar,i,t,quiet,boss,drive){
  const part=(bar>>3)%4;
  if(quiet){
   // fernes Hornsignal zwischen den Wellen
   if(bar%2===0&&(i===0||i===6)){
    voice('reed',keys,ch[i?4:2]+12,t,tick*(i?8:5),.05,i?.3:-.3,.12,.9,900,600);
   }
   return;
  }
  const notes=(part<2?hook:answer)[bar%8];
  for(const [pos,n,len] of notes)if(i===pos){
   const L=len*tick*.92;
   voice('reed',keys,n,t,L,.085,-.2,.07,.5,1700,1100,-5);       // Hörner
   voice('drive',keys,n-12,t+.01,L,.06,.25,.09,.5,1200,800,5);  // Posaunen
   if(boss||drive||part%2)voice('drive',keys,n,t,L,.045,0,.03,.4,3000,1600); // Trompeten obenauf
  }
  // Blechakzente auf die schweren Zählzeiten, wenn es eng wird
  if((boss||drive)&&(i===0||i===8)){
   for(const k of [1,2,3])voice('drive',keys,ch[k]+12,t,tick*1.6,.05,(k-2)*.4,.012,.25,2600,900);
  }
 }
 function rhythm(ch,bar,i,t,boss,drive,pressure){
  const fill=bar%4===3,hot=drive||boss||pressure;
  // große Trommel
  const low=boss?[0,2,6,8,10,14]:hot?[0,6,8,14]:[0,8];
  if(low.includes(i))clip('kick',drums,t,i%8===0?.42:.28,.82);
  // Pauken auf Grundton und Quinte
  const timp=bar%2?[0,3,6,10,12]:[0,6,8,11,14];
  if(timp.includes(i)){
   const n=ch[0]+12+(i===6||i===11?7:0);
   clip('tom',drums,t,(i===0?.2:.13)*(hot?1.2:1),hz(n)/109,i%8<4?-.25:.25);
  }
  // Marschtrommel: durchlaufende Sechzehntel mit Akzenten, Wirbel am Ende jeder vierten Taktgruppe
  const acc=i===4||i===12||(i===10&&bar%2===1)||(i===7&&hot);
  clip('snare',drums,t+(i%2?.006:0),acc?.2:(i%2?.035:.06)*(hot?1.3:1),acc?1.18:1.3,acc?0:(i%2?.2:-.2));
  if(fill&&i>=12)clip('snare',drums,t+tick*.5,.07+.02*(i-12),1.3,.1);
  if(i===0&&bar%8===0)clip('swell',drums,t,.13,.8);
  if(i===8&&bar%8===7)clip('swell',drums,t,.16,.9);
  // tiefe Streicher: gestoßene Achtel, unter Druck Sechzehntel
  if(i%2===0||hot){
   const n=ch[0]+12+(i%2?12:[0,0,7,0,0,0,7,12][(i>>1)%8]);
   voice('drive',bass,n,t,tick*.9,i%4===0?.2:.14,0,.008,.09,hot?1300:800,300);
   voice('velvet',bass,n-12,t,tick*.9,.09,0,.01,.09,240,130);
  }
 }
