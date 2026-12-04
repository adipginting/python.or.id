'use strict';
const fixture = __DATA__;
const labels={beranda:'Beranda',acara:'Acara',komunitas:'Komunitas',arsip:'Arsip',belajar:'Belajar',tentang:'Tentang',kontribusi:'Ajukan acara','kode-etik':'Kode Etik'};
const main=document.querySelector('#main');
const hero=main.querySelector('.hero').outerHTML;
const e=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const enc=encodeURIComponent;
const safe=v=>{try{const u=new URL(v);return u.protocol==='https:'?u.href:''}catch{return ''}};
const ext=(url,label)=>safe(url)?'<a href="'+e(safe(url))+'">'+e(label)+' ↗</a>':'';
const options=(values,selected,placeholder)=>'<option value="">'+e(placeholder)+'</option>'+values.map(v=>'<option'+(v===selected?' selected':'')+'>'+e(v)+'</option>').join('');
const select=(label,name,values,q,placeholder)=>'<label>'+e(label)+'<select name="'+name+'">'+options(values,q.get(name),placeholder)+'</select></label>';
const search=(label,q)=>'<label>'+label+'<input type="search" name="q" value="'+e(q.get('q'))+'" placeholder="Ketik kata kunci"></label>';
const matches=(q,obj)=>!q.get('q')||obj.toLocaleLowerCase('id').includes(q.get('q').trim().toLocaleLowerCase('id'));
const header=(title,desc)=>'<div class="section-head"><h1>'+e(title)+'</h1><p class="sub">'+e(desc)+'</p></div>';
const box=content=>'<div class="wrap">'+content+'</div>';
const grid=(rows,card)=>rows.length?'<div class="grid">'+rows.map(card).join('')+'</div>':'<div class="card"><h3>Tidak ada hasil</h3><p>Coba kata kunci lain atau reset filter.</p></div>';
const rowForm=(route,controls)=>'<form class="control-row" data-route="'+route+'">'+controls+'<button>Terapkan</button><a href="#'+route+'">Reset</a></form>';
const chip=(label,klass='')=>'<span class="chip '+klass+'">'+e(label)+'</span>';
const eventHref=ev=>'#acara/'+enc(ev.slug);
const eventCard=ev=>'<article class="card"><div class="eyebrow">'+e(ev.city||'Daring')+'</div><h3><a href="'+eventHref(ev)+'">'+e(ev.title)+'</a></h3><p>'+e(ev.time)+'</p><p>'+e(ev.format)+' · '+e(ev.level)+'</p>'+chip(ev.status,ev.status.startsWith('Dibatalkan')?'cancelled':ev.phase==='proposed'?'proposed':'')+'</article>';
const archiveCard=a=>'<article class="card"><p>'+e(a.date||'Tanpa tanggal')+'</p><div>'+chip(a.category)+'<h3><a href="#arsip/'+enc(a.slug)+'">'+e(a.title)+'</a></h3><p>'+e(a.summary)+'</p></div></article>';
const detailHeading=(parent,ev,title)=>'<div class="section-head"><p class="breadcrumbs"><a href="#'+parent+'">'+labels[parent]+'</a> / '+e(ev)+'</p><h1>'+e(title)+'</h1></div>';
const dateSort=(a,b)=>a.date.localeCompare(b.date);
const cities=[...new Set(fixture.events.concat(fixture.chapters).map(x=>x.city).filter(Boolean))].sort((a,b)=>a.localeCompare(b,'id'));
function home(){
 const upcoming=fixture.events.filter(x=>x.phase==='upcoming'&&!x.status.startsWith('Dibatalkan')).sort(dateSort).slice(0,3);
 const proposal=fixture.events.find(x=>x.phase==='proposed');
 return hero+box('<section class="section"><div class="titleline"><h2>Acara terdekat</h2><a href="#acara">Semua acara →</a></div>'+grid(upcoming,eventCard)+'</section>'+
 '<section class="section"><div class="titleline"><h2>Komunitas lokal</h2><a href="#komunitas">Cari grup →</a></div><div class="join"><p class="eyebrow">Terhubung di kotamu</p><h3>Mulai dari grup lokal atau ikuti acara daring.</h3><p>Jakarta, Bandung, Jogja, Makassar, dan kota lain.</p></div></section>'+
 '<section class="section"><div class="titleline"><h2>Dari arsip</h2><a href="#arsip">Jelajahi arsip →</a></div><div class="list">'+fixture.archive.slice(0,2).map(archiveCard).join('')+'</div></section>'+
 (proposal?'<section class="section"><div class="join"><p class="eyebrow">Usulan kegiatan</p><h3>'+e(proposal.title)+'</h3><p>Belum ada tanggal, venue, atau registrasi yang dikonfirmasi.</p><a href="'+eventHref(proposal)+'">Lihat konsep →</a></div></section>':''));
}
function events(q){
 const phase=q.get('periode')||'Akan datang';
 const keys={'Akan datang':'upcoming','Lampau':'past','Usulan':'proposed'};
 let rows=fixture.events.filter(x=>x.phase===(keys[phase]||'upcoming')&&(!q.get('kota')||x.city===q.get('kota'))&&(!q.get('format')||x.format===q.get('format'))&&(!q.get('tingkat')||x.level===q.get('tingkat'))&&matches(q,x.title+' '+x.body)).sort(dateSort);
 if(phase==='Lampau')rows.reverse();
 return box(header('Acara Python','Temukan kopdar, lokakarya, dan acara daring dari komunitas lokal.')+rowForm('acara',select('Periode','periode',Object.keys(keys),q,'Akan datang (bawaan)')+select('Kota','kota',cities,q,'Semua kota')+select('Format','format',['Tatap muka','Daring','Hibrida'],q,'Semua format')+select('Tingkat','tingkat',['Ramah pemula','Menengah','Semua tingkat'],q,'Semua tingkat')+search('Cari acara',q))+'<p class="count" role="status">'+rows.length+' acara · '+e(phase)+'</p>'+grid(rows,eventCard));
}
function detail(ev){
 return box(detailHeading('acara',ev.city||'Daring',ev.title)+'<div class="content-layout"><article class="card article"><h2>Tentang acara</h2><p>'+e(ev.body)+'</p>'+(ev.source?'<h2>Sumber</h2><p>'+ext(ev.source,'Buka halaman penyelenggara')+'</p>':'')+'</article><aside class="card"><dl><dt>Waktu</dt><dd>'+e(ev.time)+'</dd><dt>Tempat</dt><dd>'+e(ev.venue)+'</dd><dt>Format</dt><dd>'+e(ev.format)+'</dd><dt>Status</dt><dd>'+chip(ev.status,ev.phase==='proposed'?'proposed':ev.status.startsWith('Dibatalkan')?'cancelled':'')+'</dd></dl>'+((ev.phase==='upcoming'&&!ev.status.startsWith('Dibatalkan')&&safe(ev.rsvp))?ext(ev.rsvp,'Daftar di halaman penyelenggara'):'<p>Tidak ada pendaftaran aktif.</p>')+'</aside></div>');
}
function chapters(q){
 const rows=fixture.chapters.filter(c=>(!q.get('kota')||q.get('kota')===c.city)&&matches(q,c.name+' '+c.city+' '+c.province));
 return box(header('Komunitas lokal','Temukan teman belajar dan acara di kotamu.')+rowForm('komunitas',select('Kota','kota',[...new Set(fixture.chapters.map(x=>x.city))].sort(),q,'Semua kota')+search('Cari komunitas',q))+'<p class="count" role="status">'+rows.length+' grup</p>'+grid(rows,c=>'<article class="card"><div class="eyebrow">'+e(c.city)+' · '+e(c.province)+'</div><h3>'+e(c.name)+'</h3><p>'+e(c.note)+'</p>'+(ext(c.channel,'Lihat kanal komunitas')||'')+'</article>'));
}
function archive(q){
 const years=[...new Set(fixture.archive.map(a=>a.date.slice(0,4)).filter(Boolean))].sort().reverse().concat('Tanpa tanggal');
 const cols=[...new Set(fixture.archive.map(a=>a.category))].sort();
 const rows=fixture.archive.filter(a=>(!q.get('tahun')||(a.date.slice(0,4)||'Tanpa tanggal')===q.get('tahun'))&&(!q.get('kategori')||a.category===q.get('kategori'))&&matches(q,a.title+' '+a.summary)).sort((a,b)=>dateSort(b,a));
 return box(header('Arsip Python ID','Cari pengumuman, materi, dan catatan dari kegiatan sebelumnya.')+rowForm('arsip',select('Tahun','tahun',years,q,'Semua tahun')+select('Kategori','kategori',cols,q,'Semua kategori')+search('Cari arsip',q))+'<p class="count" role="status">'+rows.length+' entri</p>'+(rows.length?'<div class="list">'+rows.map(archiveCard).join('')+'</div>':grid([],archiveCard)));
}
function archiveDetail(a){return box(detailHeading('arsip',a.category,a.title)+'<article class="card article"><p>'+e(a.date||'Tanggal asli tidak diketahui')+'</p><p>'+e(a.summary)+'</p>'+((a.source)?'<p>'+ext(a.source,'Buka sumber asli')+'</p>':'')+(a.event?'<p><a href="#acara/'+enc(a.event)+'">Lihat acara terkait</a></p>':'')+'</article>')}
const pages={
belajar:['Belajar Python','Mulai dari tutorial resmi, lalu praktik bersama komunitas.','<ul><li>'+ext('https://docs.python.org/3/tutorial/','Tutorial resmi Python')+'</li><li><a href="#acara?tingkat=Ramah+pemula">Acara ramah pemula</a></li><li><a href="#arsip?kategori=Materi">Materi dari arsip</a></li></ul>'],
tentang:['Tentang Python Indonesia','Ruang bagi pengguna dan pembelajar Python di Indonesia.','<p>'+ext('https://www.python.or.id/','Situs Python Indonesia saat ini')+' · '+ext('https://t.me/PythonID','Kanal komunitas Python ID')+'</p>'],
kontribusi:['Ajukan acara','Ingin mengadakan kopdar atau lokakarya di kotamu?','<p>Siapkan judul, waktu dan zona waktu, kota atau format daring, deskripsi, dan tautan pendaftaran. Usulan diperiksa pengurus sebelum tampil.</p><p><strong>Prototipe:</strong> formulir publik belum aktif. '+ext('https://t.me/PythonID','Kanal komunitas Python ID')+'</p>'],
'kode-etik':['Kode Etik','Semua acara perlu menyediakan aturan dan cara melapor yang jelas.','<p>Kanal pelaporan khusus Python ID perlu disetujui pengurus sebelum publikasi. Untuk prototipe, lihat '+ext('https://policies.python.org/python.org/code-of-conduct/','referensi Kode Etik PSF')+'.</p>']
};
function render(focus){
 const raw=location.hash.slice(1);
 if(raw==='main'){main.focus();return}
 const qi=raw.indexOf('?'), path=qi<0?raw:raw.slice(0,qi), q=new URLSearchParams(qi<0?'':raw.slice(qi+1));
 const [route='beranda',slug]=path.split('/');
 const key=route||'beranda';
 let html='';
 if(key==='beranda')html=home();
 if(key==='acara')html=slug?(fixture.events.find(x=>enc(x.slug)===slug)?detail(fixture.events.find(x=>enc(x.slug)===slug)):''):events(q);
 if(key==='komunitas')html=chapters(q);
 if(key==='arsip')html=slug?(fixture.archive.find(x=>enc(x.slug)===slug)?archiveDetail(fixture.archive.find(x=>enc(x.slug)===slug)):''):archive(q);
 if(pages[key]){const [t,d,h]=pages[key];html=box(header(t,d)+'<article class="card">'+h+'</article>')}
 main.innerHTML=html||box(header('Halaman tidak ditemukan','Periksa tautan atau kembali ke beranda.')+'<a class="btn" href="#beranda">Ke beranda</a>');
 document.title=(main.querySelector('h1')?.textContent||'Prototipe')+' · Python Indonesia';
 document.querySelectorAll('[data-nav]').forEach(a=>a.dataset.nav===key?a.setAttribute('aria-current',slug?'location':'page'):a.removeAttribute('aria-current'));
 if(focus){window.scrollTo(0,0);main.focus({preventScroll:true})}
}
document.querySelector('.skip').addEventListener('click',event=>{event.preventDefault();main.focus()});
main.addEventListener('submit',event=>{
 const route=event.target.dataset.route;
 if(!route)return;
 event.preventDefault();
 const q=new URLSearchParams([...new FormData(event.target)].filter(([,v])=>String(v).trim()));
 const next='#'+route+(q.size?'?'+q.toString():'');
 if(location.hash===next)render(true);else location.hash=next;
});
window.addEventListener('hashchange',()=>render(true));render(false);
