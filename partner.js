// Partnerlinks an einer Stelle. Leer = es erscheint nichts. Ein Link gilt für alle Seiten oder je Land: {de:'https://…',usa:'https://…','*':'https://…'}
const PARTNER={
'Roborock Saros 20 Flow':'',
'Roborock Saros Z70':'',
'Ecovacs Deebot X12S':'',
'Ecovacs Goat O800 RTK':'',
'Ecovacs Goat A1600 LiDAR Pro':'',
'Segway Navimow i210 LiDAR Pro':'',
'Dreame X60 Pro Ultra':'',
'Reachy Mini':'',
'ROBOTIS AI Worker':'',
kurs:'' // DataCamp, erscheint auf der Python-Seite unter den Aufgaben
};
{const W={de:['Anzeige','Zum Shop','Bei Links mit dem Hinweis „Anzeige“ bekommen wir eine Provision, wenn Sie etwas kaufen. Der Preis bleibt für Sie gleich.','Weiterlernen: Python-Kurse bei DataCamp'],en:['Ad','Go to the shop','We earn a commission on links marked “Ad” if you buy something. The price stays the same for you.','Keep learning: Python courses at DataCamp'],fr:['Publicité','Voir la boutique','Les liens marqués « Publicité » nous rapportent une commission si vous achetez. Le prix reste le même pour vous.'],it:['Pubblicità','Vai al negozio','Con i link indicati come «Pubblicità» riceviamo una commissione se acquistate. Per voi il prezzo resta uguale.'],es:['Publicidad','Ir a la tienda','Con los enlaces marcados como «Publicidad» recibimos una comisión si usted compra. El precio es el mismo para usted.'],da:['Annonce','Til butikken','Vi får provision via links mærket »Annonce«, hvis du køber noget. Prisen er den samme for dig.'],sv:['Annons','Till butiken','Vi får provision via länkar märkta ”Annons” om du köper något. Priset är detsamma för dig.'],nb:['Annonse','Til butikken','Vi får provisjon via lenker merket «Annonse» hvis du kjøper noe. Prisen er den samme for deg.']};
const w=W[document.documentElement.lang.slice(0,2)]||W.en,land=(location.hostname.match(/^(?:www\.)?([a-z]+)-(?:pai|pyai)\./)||[])[1]||'';
const link=n=>{const p=PARTNER[n],u=p&&typeof p=='object'?p[land=='d'?'de':land]||p['*']:p;return /^https:\/\//.test(u||'')?u.replace(/"/g,'%22'):''};
window.partner=(n,t)=>{const u=link(n);return u?`<a class="btn pri part" href="${u}" target="_blank" rel="sponsored noopener">${t||w[1]} <small>${w[0]}</small></a>`:''};
const dl=document.getElementById('dl');
if(dl){const tu=()=>{let n=0;for(const c of dl.querySelectorAll('.card')){const h=partner(c.querySelector('h3').textContent);if(!h)continue;n++;if(!c.querySelector('.part'))c.querySelector('.ft').insertAdjacentHTML('beforeend',h)}if(n&&!document.getElementById('ph'))dl.insertAdjacentHTML('beforebegin',`<p class="sm mut" id="ph">${w[2]}</p>`)};
new MutationObserver(tu).observe(dl,{childList:true});tu()}
const st=document.getElementById('stand');if(st&&link('kurs')&&w[3])document.getElementById('urk').insertAdjacentHTML('afterend',`<p style="margin:22px 0 0">${partner('kurs',w[3])}</p><p class="sm mut">${w[2]}</p>`);
document.head.insertAdjacentHTML('beforeend','<style>.part{gap:8px;margin:6px 0}.part small{flex:none;font-size:12px;font-weight:600;border:1px solid #ffffff99;border-radius:6px;padding:1px 6px}</style>')}
