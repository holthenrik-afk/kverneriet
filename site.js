/* Kverneriet — site behaviour. No frameworks. Motion is short and flat (DS); the only scroll-driven thing is a
   one-time 240 ms fade-in of card groups, and it only runs where IntersectionObserver exists. */
(function(){
  'use strict';

  /* ---------- Language (Norwegian default, English via the header toggle) ---------- */
  var LANG='no';
  try{LANG=localStorage.getItem('kv-lang')||'no';}catch(e){}
  if(LANG!=='no'&&LANG!=='en')LANG='no';

  function dict(){
    var base=(window.KV_I18N&&window.KV_I18N[LANG])||{};
    var gen=(window.KV_I18N_GEN&&window.KV_I18N_GEN[LANG])||{};
    var d={};for(var k in base)d[k]=base[k];for(var g in gen)d[g]=gen[g];return d;
  }
  function t(key){return dict()[key];}
  function applyLang(lang){
    LANG=lang==='en'?'en':'no';
    try{localStorage.setItem('kv-lang',LANG);}catch(e){}
    document.documentElement.lang=LANG==='en'?'en':'nb';
    var d=dict();
    document.querySelectorAll('[data-i18n]').forEach(function(el){
      var s=d[el.getAttribute('data-i18n')];
      if(s===undefined)return;
      if(el.hasAttribute('data-i18n-n'))s=s.split('{n}').join(el.getAttribute('data-i18n-n'));
      el.textContent=s;
      if(el.hasAttribute('data-label'))el.setAttribute('data-label',s);
    });
    document.querySelectorAll('[data-i18n-title]').forEach(function(el){
      var s=d[el.getAttribute('data-i18n-title')];
      if(s!==undefined)el.setAttribute('title',s);
    });
    document.querySelectorAll('[data-i18n-ph]').forEach(function(el){
      var s=d[el.getAttribute('data-i18n-ph')];
      if(s!==undefined)el.setAttribute('placeholder',s);
    });
    document.querySelectorAll('[data-i18n-label]').forEach(function(el){
      var s=d[el.getAttribute('data-i18n-label')];
      if(s!==undefined)el.setAttribute('aria-label',s);
    });
    document.querySelectorAll('[data-i18n-html]').forEach(function(el){
      var s=d[el.getAttribute('data-i18n-html')];
      if(s!==undefined)el.innerHTML=s;
    });
    document.querySelectorAll('.lang-switch [data-lang]').forEach(function(b){
      var on=b.getAttribute('data-lang')===LANG;
      b.classList.toggle('is-on',on);b.setAttribute('aria-pressed',on?'true':'false');
    });
    document.dispatchEvent(new CustomEvent('kv:lang',{detail:{lang:LANG}}));
  }
  window.KVGetLang=function(){return LANG;};
  window.KVT=function(key){return t(key);};
  document.addEventListener('click',function(e){
    var b=e.target.closest('.lang-switch [data-lang]');
    if(b)applyLang(b.getAttribute('data-lang'));
  });

  /* ---------- Sporing ----------
     Alle konverteringsknapper og utgående bestillingslenker har data-track="kategori:sted:kanal".
     Klikk pushes til window.dataLayer, sendes til GA4 med gtag (taggen settes inn av
     tools/chrome.py) og som et kv:track-event. OrderX-lenkene bærer i tillegg UTM-parametre. */
  window.dataLayer=window.dataLayer||[];
  var VENUE_RE=/^(majorstua|solli|tonsberg)$/;
  function ga(name,params){if(typeof window.gtag==='function')window.gtag('event',name,params);meta(name,params);}
  /* De samme hendelsene går til Meta-pikselen. fbq finnes bare når gjesten har sagt ja til
     informasjonskapsler. Schedule, Lead, Contact og InitiateCheckout er Metas standardhendelser, resten er egne.
     BookingStarted og InitiateCheckout sendes én gang per side. InitiateCheckout er at gjesten har kommet til
     skjemaet med navn og telefon i Zenchef, og kan brukes som optimaliseringsmål i Meta. */
  var META={booking_created:'Schedule',group_request:'Lead',click_call:'Contact',open_booking:'OpenBooking',
    open_group_booking:'OpenGroupBooking',zc_choose_pax:'BookingStarted',zc_choose_date:'BookingStarted',
    zc_choose_slot:'BookingSlotChosen',zc_click_order:'BookingOrderClick',zc_choose_offer:'BookingOfferChosen',
    zc_begin_checkout:'InitiateCheckout',click_takeaway:'TakeawayClick',click_giftcard:'GiftcardClick'};
  var META_STD={Schedule:1,Lead:1,Contact:1,InitiateCheckout:1},META_ONCE={BookingStarted:1,InitiateCheckout:1},metaOnce={};
  function meta(name,params){
    var ev=META[name];if(!ev||typeof window.fbq!=='function')return;
    if(META_ONCE[ev]){if(metaOnce[ev])return;metaOnce[ev]=1;}
    var d={content_name:(params&&params.kv_venue)||pageVenue()};
    if(params&&params.guests!=null)d.num_guests=params.guests;
    window.fbq(META_STD[ev]?'track':'trackCustom',ev,d);
  }
  function gaName(parts){
    var s=parts.join(':');
    if(parts[0]==='order')return 'click_takeaway';
    if(parts[0]==='booking'&&parts[2]==='group')return 'group_request';
    if(/:group$/.test(s))return 'open_group_booking';
    if(/(^|:)book(:|$)/.test(s))return 'open_booking';
    if(/(^|:)takeaway(:|$)/.test(s))return 'open_takeaway';
    if(parts[0]==='giftcard')return 'click_giftcard';
    if(parts[0]==='media')return 'click_press';
    return 'kv_click';
  }
  function pageVenue(){return document.body.getAttribute('data-venue')||'';}
  function track(name,extra){
    var parts=String(name).split(':');
    var payload={event:'kv_click',kv_action:parts[0]||'',kv_venue:parts[1]||'',kv_channel:parts[2]||'',kv_page:location.pathname||'index.html',kv_lang:LANG};
    if(extra)for(var k in extra)payload[k]=extra[k];
    window.dataLayer.push(payload);
    var venue=parts.filter(function(p){return VENUE_RE.test(p);})[0]||pageVenue();
    ga(gaName(parts),{kv_track:String(name),kv_venue:venue,kv_channel:parts[2]||'',kv_page:payload.kv_page});
    document.dispatchEvent(new CustomEvent('kv:track',{detail:payload}));
  }
  window.KVTrack=track;
  document.addEventListener('click',function(e){
    var el=e.target.closest('[data-track]');
    if(el){track(el.getAttribute('data-track'));return;}
    var tel=e.target.closest('a[href^="tel:"]');
    if(tel)ga('click_call',{kv_venue:pageVenue(),kv_page:location.pathname});
  },true);

  /* Zenchef-rammen i bookingen sender hendelser til siden med postMessage (zcf-bookings-*). De
     sendes videre til GA4 med rene navn. view_item_list er klikk på «Bestille», add_to_cart er valgt
     opplevelse (for eksempel Quick Gourmet) og begin_checkout er skjemaet med kontaktinfo (testet 05.12.2026). booking_created er hovedmålet og arver kilden (UTM, gclid)
     fra besøket. Bare antall gjester, dato og tid følger med, aldri noe om gjesten. */
  var ZC_EVENTS={'zcf-bookings-booking_created':'booking_created','zcf-bookings-choose_pax':'zc_choose_pax',
    'zcf-bookings-choose_date':'zc_choose_date','zcf-bookings-choose_slot':'zc_choose_slot',
    'zcf-bookings-choose_room':'zc_choose_room','zcf-bookings-open_calendar':'zc_open_calendar',
    'zcf-bookings-view_item_list':'zc_click_order','zcf-bookings-add_to_cart':'zc_choose_offer',
    'zcf-bookings-begin_checkout':'zc_begin_checkout'};
  var ZC_FIELDS={pax:'guests',nb_guests:'guests',date:'zc_date',day:'zc_date',time:'zc_time',slot:'zc_time'};
  window.addEventListener('message',function(e){
    if(e.origin!=='https://bookings.zenchef.com'||!e.data||typeof e.data!=='object')return;
    var name=ZC_EVENTS[e.data.type];if(!name)return;
    var venue='';
    Array.prototype.forEach.call(document.querySelectorAll('.bk-frame iframe'),function(f){if(f.contentWindow===e.source)venue=f.getAttribute('data-venue')||'';});
    var p={kv_venue:venue||pageVenue(),kv_page:location.pathname},d=e.data.data||{};
    for(var k in ZC_FIELDS){var v=d[k];if(typeof v==='number'||(typeof v==='string'&&v.length<=20))p[ZC_FIELDS[k]]=v;}
    window.dataLayer.push({event:name,kv_venue:p.kv_venue});
    ga(name,p);
  });

  /* Samtykke: banneret vises til gjesten har valgt. Valget lagres i localStorage («kv-consent») og
     leses av Google-taggen i <head>. Meta-pikselen lastes bare etter ja. */
  var consentBox=document.querySelector('.consent');
  function loadMeta(){
    if(window.fbq)return;
    var n=window.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments);};
    if(!window._fbq)window._fbq=n;n.push=n;n.loaded=true;n.version='2.0';n.queue=[];
    var s=document.createElement('script');s.async=true;s.src='https://connect.facebook.net/en_US/fbevents.js';
    document.head.appendChild(s);
    window.fbq('init','1328532094743171');window.fbq('track','PageView');
  }
  function applyConsent(v){
    var g=v==='granted'?'granted':'denied';
    if(typeof window.gtag==='function')window.gtag('consent','update',{ad_storage:g,ad_user_data:g,ad_personalization:g,analytics_storage:g});
    if(v==='granted')loadMeta();
    else if(typeof window.fbq==='function')window.fbq('consent','revoke');
  }
  var stored=null;try{stored=localStorage.getItem('kv-consent');}catch(e){}
  if(stored==='granted')loadMeta();
  if(consentBox&&stored!=='granted'&&stored!=='denied')consentBox.hidden=false;
  document.addEventListener('click',function(e){
    var b=e.target.closest('[data-consent]');
    if(b){var v=b.getAttribute('data-consent');try{localStorage.setItem('kv-consent',v);}catch(err){}applyConsent(v);if(consentBox)consentBox.hidden=true;return;}
    if(e.target.closest('[data-consent-open]')&&consentBox){consentBox.hidden=false;var f=consentBox.querySelector('button');if(f)f.focus();}
  });

  /* Sticky offsets: measure the real header so section navs and anchors line up. */
  var header=document.querySelector('.site-header');
  function setStickTop(){
    if(header){document.documentElement.style.setProperty('--stick-top',header.offsetHeight+'px');}
    var navStack=document.querySelector('.nav-stack')||document.querySelector('.section-nav');
    if(navStack){document.documentElement.style.setProperty('--nav-h',navStack.offsetHeight+'px');}
  }
  setStickTop();
  window.addEventListener('resize',setStickTop);

  /* Book / take-away modal. One entry point, two modes. */
  var modal=document.getElementById('order-modal');
  var lastFocus=null;
  var modalMode='book';
  function setModalMode(mode){
    modalMode=mode==='ta'?'ta':'book';
    var seg=document.getElementById('action-mode');
    if(seg)Array.prototype.forEach.call(seg.querySelectorAll('button'),function(b){
      var on=b.getAttribute('data-amode')===modalMode;b.classList.toggle('is-on',on);b.setAttribute('aria-pressed',on?'true':'false');
    });
    var book=document.getElementById('modal-book');
    var ta=document.getElementById('modal-ta');
    if(book)book.hidden=modalMode!=='book';
    if(ta)ta.hidden=modalMode!=='ta';
    var title=document.getElementById('order-title');
    if(title){var s=t(modalMode==='book'?'act.book':'modal.title');if(s)title.textContent=s;}
  }
  function setModalVenue(slug){
    if(!modal)return;
    if(!/^(majorstua|solli|tonsberg)$/.test(slug||''))slug='';
    var seg=document.getElementById('modal-venue');
    if(seg)Array.prototype.forEach.call(seg.querySelectorAll('button'),function(b){var on=b.getAttribute('data-mvenue')===slug;b.classList.toggle('is-on',on);b.setAttribute('aria-pressed',on?'true':'false');});
    var bk=modal.querySelector('.bk');
    if(bk&&bk._kv)bk._kv.setVenue(slug);
    modal.classList.toggle('is-novenue',!slug);
    var taPick=document.getElementById('modal-ta-pick');
    if(taPick)taPick.hidden=!!slug;
    Array.prototype.forEach.call(modal.querySelectorAll('#modal-ta .order-group[data-venue]'),function(g){g.hidden=g.getAttribute('data-venue')!==slug;});
  }
  function openModal(mode,opts){
    if(!modal)return;
    opts=opts||{};
    setModalMode(mode);
    setModalVenue(opts.venue||document.body.getAttribute('data-venue')||'');
    var bk=modal.querySelector('.bk');
    if(bk&&bk._kv){
      bk._kv.setMode(opts.bookMode||'online');
      bk._kv.reset();
    }
    var anl=bk&&bk.querySelector('.bk-large [name="occasion"]');
    if(anl&&opts.occasion){anl.value=opts.occasion;anl.setAttribute('data-auto','1');}
    else if(anl&&anl.getAttribute('data-auto')){anl.value='';anl.removeAttribute('data-auto');}
    var notat=bk&&bk.querySelector('.bk-online__notat');
    if(notat){
      if(opts.occasion){var o=opts.occasion.toLowerCase();notat.textContent=((window.KVT&&window.KVT('book.occasionNote'))||notat.textContent).split('{o}').join(o);notat.hidden=false;}
      else notat.hidden=true;
    }
    lastFocus=document.activeElement;
    modal.classList.add('is-open');
    document.body.style.overflow='hidden';
    if(bk&&bk._kv&&bk._kv.loadFrame)bk._kv.loadFrame();
    var close=modal.querySelector('.modal__close');
    if(close)close.focus();
  }
  function closeModal(){
    if(!modal)return;
    modal.classList.remove('is-open');
    document.body.style.overflow='';
    if(lastFocus)lastFocus.focus();
  }
  document.addEventListener('click',function(e){
    var book=e.target.closest('[data-book-open]');
    if(book){e.preventDefault();openModal('book',{venue:book.getAttribute('data-book-venue'),bookMode:book.getAttribute('data-book-mode'),occasion:book.getAttribute('data-book-occasion')});return;}
    var opener=e.target.closest('[data-order-open]');
    if(opener){e.preventDefault();openModal('ta');return;}
    var amode=e.target.closest('#action-mode [data-amode]');
    if(amode){setModalMode(amode.getAttribute('data-amode'));return;}
    var mvenue=e.target.closest('#modal-venue [data-mvenue]');
    if(mvenue){setModalVenue(mvenue.getAttribute('data-mvenue'));return;}
    if(modal&&modal.classList.contains('is-open')&&e.target.closest('#modal-ta a[href]')){closeModal();return;}
    if(e.target.closest('[data-order-close]')){e.preventDefault();closeModal();}
  });
  document.addEventListener('kv:lang',function(){setModalMode(modalMode);});
  // Julebordfilmen på /julebord/: spiller uten lyd når den er synlig, pauser når den ikke er det. Pauser gjesten selv,
  // spilles den ikke av igjen automatisk. Står stille for dem som har bedt om mindre bevegelse.
  (function(){
    var filmer=document.querySelectorAll('video[data-lp-film]');
    if(!filmer.length||!('IntersectionObserver' in window))return;
    if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)return;
    var io=new IntersectionObserver(function(es){es.forEach(function(e){
      var f=e.target;if(f.getAttribute('data-bruker'))return;
      if(e.isIntersecting){var p=f.play();if(p&&p.catch)p.catch(function(){});}
      else if(!f.paused){f._kvAuto=true;f.pause();}
    });},{threshold:.5});
    Array.prototype.forEach.call(filmer,function(f){
      // Nettleseren pauser stum video i en skjult fane for å spare strøm. Det er ikke gjesten som har pauset.
      f.addEventListener('pause',function(){if(f._kvAuto){f._kvAuto=false;return;}if(!f.ended&&!document.hidden)f.setAttribute('data-bruker','1');});
      io.observe(f);
    });
  })();
  var modalParam=new URLSearchParams(location.search).get('modal');
  if(modalParam==='book'||modalParam==='ta')openModal(modalParam);
  document.addEventListener('keydown',function(e){
    if(e.key==='Escape'){closeModal();closeMobile();}
  });

  /* Mobile / overflow menu */
  var panel=document.getElementById('mobile-panel');
  var panelBtn=document.getElementById('menu-toggle');
  function closeMobile(){if(panel){panel.classList.remove('is-open');if(panelBtn){panelBtn.setAttribute('aria-expanded','false');panelBtn.classList.remove('is-open');}}}
  if(panelBtn&&panel){
    panelBtn.addEventListener('click',function(){
      var open=panel.classList.toggle('is-open');
      panelBtn.setAttribute('aria-expanded',open?'true':'false');
      panelBtn.classList.toggle('is-open',open);
    });
    document.addEventListener('click',function(e){
      if(!e.target.closest('#mobile-panel')&&!e.target.closest('#menu-toggle'))closeMobile();
    });
  }

  /* Scrollspy for sticky section navs. Re-scannable: pages that render their nav at
     runtime call window.KVSpyRefresh() after each render. */
  var spyNav=document.querySelector('[data-scrollspy]');
  var spyLinks=[],spySections=[],spyCurrent=null;
  function spySetActive(id){
    spyLinks.forEach(function(a){a.classList.toggle('is-active',a.getAttribute('href')==='#'+id);});
    var active=spyLinks.filter(function(a){return a.getAttribute('href')==='#'+id;})[0];
    if(active&&active.scrollIntoView){active.scrollIntoView({block:'nearest',inline:'nearest'});}
  }
  function spyOnScroll(){
    if(!spySections.length)return;
    var stack=document.querySelector('.nav-stack')||document.querySelector('.section-nav');
    var offset=(header?header.offsetHeight:64)+(stack?stack.offsetHeight:56)+64;
    var id=spyCurrent;
    for(var i=0;i<spySections.length;i++){
      if(spySections[i].getBoundingClientRect().top-offset<=0)id=spySections[i].id;
    }
    if(!id)id=spySections[0].id;
    if(id!==spyCurrent){spyCurrent=id;spySetActive(id);}
  }
  function spyRefresh(){
    if(!spyNav)return;
    spyLinks=Array.prototype.slice.call(spyNav.querySelectorAll('a[href^="#"]'));
    spySections=spyLinks.map(function(a){return document.getElementById(a.getAttribute('href').slice(1));}).filter(Boolean);
    spyCurrent=null;
    if(spySections.length){spyOnScroll();if(!spyCurrent){spyCurrent=spySections[0].id;spySetActive(spyCurrent);}}
  }
  if(spyNav){
    window.addEventListener('scroll',spyOnScroll,{passive:true});
    spyRefresh();
  }
  window.KVSpyRefresh=spyRefresh;

  /* Booking (.bk): restaurantvelger, online booking (Zenchef i en ramme inne i modalen – samme
     løsning som kverneriet.com bruker i dag) og større grupper (forespørsel som åpnes ferdig utfylt i
     e-postprogrammet, siden siden er statisk uten backend). Én instans i modalen og én i #booking på
     hver restaurantside. */
  var VENUE_NAMES={majorstua:'Majorstua',solli:'Solli',tonsberg:'Tønsberg'};
  function wireBooking(root){
    var venueSeg=root.querySelector('.bk-venue');
    var modeSeg=root.querySelector('.bk-mode');
    var online=root.querySelector('.bk-online');
    var large=root.querySelector('.bk-large');
    var sent=root.querySelector('.bk-sent');
    var frame=root.querySelector('.bk-frame');
    var zcLink=root.querySelector('.bk-zenchef-link');
    // Feltene for navn, telefon og e-post settes først inn når gjesten åpner «Større grupper». Ellers
    // tilbyr nettleseren inne i Instagram og Facebook å fylle dem ut så fort siden lastes, med teksten
    // «Hjelp oss med å ta kontakt ved å dele informasjonen din» (Henrik 07.12.2026).
    var kontakt=[];
    if(large){
      var nf=large.querySelector('[name="name"]'),ef=large.querySelector('[name="email"]');
      [nf&&nf.closest('.form-grid-2'),ef&&ef.closest('.field')].forEach(function(blokk){
        if(!blokk||!blokk.parentNode)return;
        var plass=document.createComment('kontaktfelt');
        blokk.parentNode.replaceChild(plass,blokk);
        kontakt.push({plass:plass,blokk:blokk});
      });
    }
    function visKontakt(){
      kontakt.forEach(function(k){
        if(!k.plass.parentNode)return;
        k.plass.parentNode.replaceChild(k.blokk,k.plass);
        Array.prototype.forEach.call(k.blokk.querySelectorAll('[data-i18n],[data-i18n-title]'),function(x){
          var s=x.getAttribute('data-i18n')&&t(x.getAttribute('data-i18n'));if(s)x.textContent=s;
          var st=x.getAttribute('data-i18n-title')&&t(x.getAttribute('data-i18n-title'));if(st)x.setAttribute('title',st);
        });
      });
      kontakt=[];
    }
    function zenchefUrl(slug){return root.getAttribute('data-zenchef-'+slug)||'';}
    function loadFrame(){
      if(!frame||online.hidden||root.offsetParent===null)return;
      var slug=root.getAttribute('data-venue');
      if(!slug)return;
      var url=zenchefUrl(slug);
      if(!url)return;
      var cur=frame.querySelector('iframe');
      if(cur&&cur.getAttribute('data-venue')===slug)return;
      url=url.replace(/lang=no/, 'lang='+(window.KVGetLang&&window.KVGetLang()==='en'?'en':'no'));
      frame.innerHTML='<iframe src="'+url+'" title="Online booking – Kverneriet '+(VENUE_NAMES[slug]||'')+'" loading="lazy" data-venue="'+slug+'" allow="payment"></iframe>';
      frame.classList.add('is-loaded');
    }
    var api={
      setVenue:function(slug){
        if(!VENUE_NAMES[slug])slug='';
        root.setAttribute('data-venue',slug);
        root.classList.toggle('bk--novenue',!slug);
        if(venueSeg)Array.prototype.forEach.call(venueSeg.querySelectorAll('button'),function(b){var on=!!slug&&b.getAttribute('data-bvenue')===slug;b.classList.toggle('is-on',on);b.setAttribute('aria-pressed',on?'true':'false');});
        if(zcLink&&slug&&zenchefUrl(slug))zcLink.setAttribute('href',zenchefUrl(slug));
        var fb=root.querySelector('.bk-zenchef-fallback');if(fb)fb.hidden=!slug;
        var pick=root.querySelector('.bk-pick');if(pick)pick.hidden=!!slug;
        var sb=large&&large.querySelector('button[type="submit"]');if(sb)sb.disabled=!slug;
        var intro=root.querySelector('.bk-online__intro');var thr=slug&&root.getAttribute('data-threshold-'+slug);
        if(intro){
          if(thr){intro.setAttribute('data-i18n','book.onlineIntro');intro.setAttribute('data-i18n-n',thr);var txt=t('book.onlineIntro');if(txt)intro.textContent=txt.split('{n}').join(thr);}
          else{intro.setAttribute('data-i18n','book.pickVenue');intro.removeAttribute('data-i18n-n');var p=t('book.pickVenue');if(p)intro.textContent=p;}
        }
        if(!slug&&frame){frame.innerHTML='';frame.classList.remove('is-loaded');}
        loadFrame();
      },
      setMode:function(mode){
        mode=mode==='large'?'large':'online';
        if(modeSeg)Array.prototype.forEach.call(modeSeg.querySelectorAll('button'),function(b){var on=b.getAttribute('data-mode')===mode;b.classList.toggle('is-on',on);b.setAttribute('aria-pressed',on?'true':'false');});
        if(online)online.hidden=mode!=='online';
        if(large)large.hidden=mode!=='large';
        if(mode==='large')visKontakt();
        if(large&&mode==='large'&&!large.getAttribute('data-t0'))large.setAttribute('data-t0',String(Date.now()));
        if(sent)sent.hidden=true;
        loadFrame();
      },
      loadFrame:loadFrame,
      reset:function(){
        if(sent)sent.hidden=true;
        var on=modeSeg&&modeSeg.querySelector('button.is-on');
        api.setMode(on?on.getAttribute('data-mode'):'online');
      }
    };
    root._kv=api;
    if(venueSeg)venueSeg.addEventListener('click',function(e){var b=e.target.closest('[data-bvenue]');if(b)api.setVenue(b.getAttribute('data-bvenue'));});
    if(modeSeg)modeSeg.addEventListener('click',function(e){var b=e.target.closest('[data-mode]');if(b)api.setMode(b.getAttribute('data-mode'));});
    // Antall gjester skrives som tall (Henrik 04.12.2026): totalt 1–999, under 18 år 0–999 og ikke flere enn totalt.
    // Meldingen settes mens man skriver, ellers viser nettleseren sin egen generelle melding for pattern først.
    function antall(form){
      var gj=form.querySelector('[name="guests"]'),u18=form.querySelector('[name="kids"]');
      if(gj)gj.setCustomValidity(gj.value&&!/^[1-9]\d{0,2}$/.test(gj.value)?(t('f.guestsRange')||'Skriv et tall fra 1 til 999.'):'');
      if(u18)u18.setCustomValidity(u18.value&&!/^(0|[1-9]\d{0,2})$/.test(u18.value)?(t('f.kidsRange')||'Skriv et tall fra 0 til 999.'):(gj&&gj.value&&parseInt(u18.value,10)>parseInt(gj.value,10)?(t('f.under18TooMany')||'Kan ikke være flere enn totalt antall gjester.'):''));
    }
    function wire(form){
      if(!form)return;
      form.addEventListener('submit',function(e){
        e.preventDefault();
        var tidl=form.querySelector('[name="earliest"]'),sen=form.querySelector('[name="latest"]');
        if(tidl&&sen){sen.setCustomValidity(tidl.value&&sen.value&&sen.value<tidl.value?(t('f.latestBeforeEarliest')||'Seneste start kan ikke være før tidligste start.'):'');}
        antall(form);
        if(!form.reportValidity())return;
        var btn=form.querySelector('button[type="submit"]');
        if(btn){btn.disabled=true;btn.textContent=t('f.sending')||'…';}
        var src=form.querySelector('[name="source"]');var nl=form.querySelector('[name="newsletter"]');
        var venue=root.getAttribute('data-venue');
        if(!venue){var vs=root.querySelector('.bk-venue button');if(vs)vs.focus();return;}
        track('booking:'+venue+':'+(form===large?'group':'online'),{kv_source:src?src.value:'',kv_newsletter:nl?!!nl.checked:false});
        var skjema=form===large&&root.getAttribute('data-skjema');
        if(skjema){
          // Gruppeforespørselen sendes rett fra siden (Viktor 01.12.2026). Feiler det, åpnes e-postprogrammet som før.
          var v=function(n){var el=form.querySelector('[name="'+n+'"]');return el?(el.type==='checkbox'?el.checked:el.value):'';};
          var t0=+(form.getAttribute('data-t0')||0);
          var data={venue:venue,page:location.pathname,ms:t0?Date.now()-t0:null};
          ['name','phone','email','date','earliest','latest','guests','package','kids','occasion','request','source','consent','newsletter','nettside'].forEach(function(n){data[n]=v(n);});
          fetch(skjema,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)})
            .then(function(r){return r.json().catch(function(){return {};}).then(function(j){if(!r.ok||!j.ok)throw new Error(j.feil||r.status);});})
            .then(function(){vis(true);})
            .catch(function(){track('booking:'+venue+':group-fallback');sendMail();vis(false);});
          return;
        }
        if(form===large)sendMail();
        window.setTimeout(function(){vis(false);},600);
        function vis(direkte){
          if(btn){btn.disabled=false;btn.textContent=btn.getAttribute('data-label')||btn.textContent;}
          if(online)online.hidden=true;
          if(large)large.hidden=true;
          if(sent){
            sent.hidden=false;
            var badge=sent.querySelector('.badge');
            if(badge){var base=t(direkte?'book.sentBadgeDirekte':'book.sentBadge')||'Forespørsel sendt';badge.textContent=base+' – Kverneriet '+VENUE_NAMES[venue];}
            var tekst=sent.querySelector('[data-i18n="book.sentBody"],[data-i18n="book.sentBodyDirekte"]');
            if(tekst){var k=direkte?'book.sentBodyDirekte':'book.sentBody';tekst.setAttribute('data-i18n',k);var tt=t(k);if(tt)tekst.textContent=tt;}
            if(direkte){form.reset();form.removeAttribute('data-t0');}
          }
        }
        function sendMail(){
          var to=root.getAttribute('data-email-'+venue)||'book.major@kverneriet.com';
          var f=function(n){var el=form.querySelector('[name="'+n+'"]');return (el&&el.value)||'–';};
          var body=['Gruppeforespørsel – Kverneriet '+VENUE_NAMES[venue],'','Navn: '+f('name'),'Telefon: '+f('phone'),'E-post: '+f('email'),'Dato: '+f('date'),'Tidligste start: '+f('earliest'),'Seneste start: '+f('latest'),'Totalt antall gjester: '+f('guests'),'Selskapsmeny: '+f('package'),'Gjester under 18 år: '+f('kids'),'Anledning: '+f('occasion'),'Andre ønsker: '+f('request'),'Hørte om oss via: '+f('source'),'Nyhetsbrev: '+(nl&&nl.checked?'ja':'nei'),'','(Sendt fra kverneriet.no)'].join('\r\n');
          window.location.href='mailto:'+to+'?subject='+encodeURIComponent('Gruppeforespørsel '+f('date')+' – '+f('guests')+' gjester')+'&body='+encodeURIComponent(body);
        }
      });
    }
    wire(large);
    // Bare sifre, høyst tre og uten nuller foran, også når noe limes inn
    if(large)large.addEventListener('input',function(e){var n=e.target.name;if(n!=='guests'&&n!=='kids')return;var el=e.target,ren=el.value.replace(/\D/g,'').replace(/^0+(?=\d)/,'').slice(0,3);if(ren!==el.value)el.value=ren;antall(large);});
    if(large)large.addEventListener('change',function(e){if(e.target.name==='earliest'||e.target.name==='latest'){var s=large.querySelector('[name="latest"]');if(s)s.setCustomValidity('');}});
    var today=new Date();var iso=today.getFullYear()+'-'+String(today.getMonth()+1).padStart(2,'0')+'-'+String(today.getDate()).padStart(2,'0');
    Array.prototype.forEach.call(root.querySelectorAll('input[type="date"]'),function(i){i.setAttribute('min',iso);if(!i.value)i.value=iso;});
    var again=root.querySelector('.bk-again');
    if(again)again.addEventListener('click',function(){api.reset();});
    api.setVenue(root.getAttribute('data-venue')||document.body.getAttribute('data-venue')||'');
  }
  Array.prototype.forEach.call(document.querySelectorAll('.bk'),wireBooking);
  document.addEventListener('kv:lang',function(){
    Array.prototype.forEach.call(document.querySelectorAll('.bk .bk-sent:not([hidden]) .badge'),function(b){
      var root=b.closest('.bk');var v=root.getAttribute('data-venue');if(!v)return;
      b.textContent=(t('book.sentBadge')||'')+' – Kverneriet '+VENUE_NAMES[v];
    });
  });

  /* Rolig inntoning av kortgrupper første gang de kommer i syne (én gang, kort, flat).
     Grupper som allerede er i viewporten ved lasting vises med en gang. */
  if('IntersectionObserver' in window&&!window.matchMedia('(prefers-reduced-motion: reduce)').matches){
    var groups=document.querySelectorAll('.venue-trio,.grid-3,.occ-grid,.gallery-grid,.media-scroller,.faq');
    var io=new IntersectionObserver(function(entries){
      entries.forEach(function(en){if(en.isIntersecting){en.target.classList.add('is-in');io.unobserve(en.target);}});
    },{rootMargin:'0px 0px -10% 0px',threshold:0.05});
    Array.prototype.forEach.call(groups,function(g){
      var r=g.getBoundingClientRect();
      if(r.top<window.innerHeight&&r.bottom>0)return;
      g.classList.add('reveal');io.observe(g);
    });
  }

  /* Bakgrunnsvideo: forsiden, Majorstua, Solli og take-away (chrome.bg_video i Python).
     Ren dekor, så den lastes bare der den gir noe:
     – ikke for dem som har slått av bevegelse, eller som er i datasparemodus eller på 2G
       der nettleseren forteller det (Chrome/Android). Safari og Firefox oppgir ingenting
       om dette, så «Lav datamodus» på iPhone kan ikke oppdages fra en nettside.
     – ikke før resten av siden er lastet, så den ikke stjeler båndbredde fra innholdet
     – ikke før feltet er i nærheten av skjermen, og den pauses når det forsvinner
     Er feltet høyere enn 4:5 – en telefon på høykant – hentes mobilfila, som er beskåret
     til midten og bare en firedel så stor. Det er feltets form som avgjør, ikke
     skjermbredden, så et nettbrett på høykant får mobilfila og en telefon på tvers ikke.
     Pauseknappen kreves av WCAG 2.2.2, og valget huskes på tvers av sidene. */
  (function(){
    var vids=[].slice.call(document.querySelectorAll('video[data-bg-video]'));
    if(!vids.length||!('IntersectionObserver' in window))return;
    var nett=navigator.connection||{};
    if(window.matchMedia('(prefers-reduced-motion: reduce)').matches||nett.saveData||/(^|-)2g$/.test(nett.effectiveType||''))return;
    var pauset=false;try{pauset=localStorage.getItem('kv-video')==='pause';}catch(e){}
    // Videoen ligger absolutt i seksjonen sin. Let etter knappen og mål formen derfra,
    // ikke fra nærmeste forelder, som kan være et <picture> rundt bildet.
    function felt(v){return v.closest('section')||v.parentElement;}
    function knapp(v){return felt(v).querySelector('[data-bg-video-knapp]');}
    function merk(){
      vids.forEach(function(v){
        var b=knapp(v);if(!b)return;
        var k=pauset?'video.play':'video.pause';
        b.setAttribute('aria-label',(window.KVT&&window.KVT(k))||(pauset?'Spill av bakgrunnsvideoen':'Sett bakgrunnsvideoen på pause'));
        b.classList.toggle('er-pauset',pauset);
      });
    }
    function last(v){
      if(v.kvLastet)return;
      v.kvLastet=true;
      var r=felt(v).getBoundingClientRect();
      var mobil=v.getAttribute('data-src-mobil');
      v.kvMobil=Boolean(mobil&&r.width/r.height<=0.8);
      v.src=v.kvMobil?mobil:v.getAttribute('data-src');
      v.addEventListener('playing',function(){
        v.classList.add('spiller');
        var b=knapp(v);if(b)b.hidden=false;
      },{once:true});
    }
    function spill(v){
      if(pauset||document.hidden||!v.kvSynlig)return;
      last(v);
      var p=v.play();if(p&&p.catch)p.catch(function(){});
    }
    var io=new IntersectionObserver(function(es){
      es.forEach(function(e){
        var v=e.target;v.kvSynlig=e.isIntersecting;
        if(e.isIntersecting)spill(v);else if(v.kvLastet)v.pause();
      });
    },{rootMargin:'200px 0px'});
    function begynn(){
      vids.forEach(function(v){
        // Har gjesten satt videoen på pause tidligere, vises knappen med en gang, så den kan startes igjen.
        if(pauset){var b=knapp(v);if(b)b.hidden=false;}
        io.observe(v);
      });
      merk();
    }
    // Ikke requestIdleCallback: i en travel fane kan den vente i et kvarter. Etter load er
    // det viktige på siden ferdig, så en kort, fast pause er nok.
    function etterpa(){window.setTimeout(begynn,250);}
    if(document.readyState==='complete')etterpa();else window.addEventListener('load',etterpa);
    document.addEventListener('click',function(e){
      var b=e.target.closest('[data-bg-video-knapp]');if(!b)return;
      pauset=!pauset;
      try{localStorage.setItem('kv-video',pauset?'pause':'spill');}catch(x){}
      vids.forEach(function(v){if(pauset)v.pause();else spill(v);});
      merk();
    });
    function lesValg(){
      try{pauset=localStorage.getItem('kv-video')==='pause';}catch(e){}
      vids.forEach(function(v){
        if(pauset){v.pause();var b=knapp(v);if(b)b.hidden=false;}
      });
      merk();
    }
    document.addEventListener('visibilitychange',function(){
      if(!document.hidden)lesValg();
      vids.forEach(function(v){if(document.hidden)v.pause();else spill(v);});
    });
    window.addEventListener('pageshow',function(e){
      if(!e.persisted)return;
      lesValg();vids.forEach(spill);
    });
    var vent;
    window.addEventListener('resize',function(){
      window.clearTimeout(vent);
      vent=window.setTimeout(function(){
        vids.forEach(function(v){
          if(!v.kvLastet||!v.kvMobil)return;
          var r=felt(v).getBoundingClientRect();
          if(r.width/r.height<=0.8)return;
          var t=v.currentTime;
          v.kvMobil=false;
          v.src=v.getAttribute('data-src');
          v.addEventListener('loadedmetadata',function(){try{v.currentTime=t;}catch(e){}},{once:true});
          spill(v);
        });
      },300);
    });
    document.addEventListener('kv:lang',merk);
  })();

  /* Dagen hos Kverneriet: stegene går av seg selv med en linje som fylles. Stopper for godt når
     gjesten klikker et steg, går inn med tastaturet eller trykker på pauseknappen (WCAG 2.2.2), og
     tar pause når musen er over eller seksjonen er utenfor skjermen. Står stille for den som har
     bedt om mindre bevegelse. */
  Array.prototype.forEach.call(document.querySelectorAll('[data-dognet]'),function(rot){
    var steg=Array.prototype.slice.call(rot.querySelectorAll('[data-dognet-steg]'));
    if(steg.length<2)return;
    var varighet=6000,cur=0,brukt=0,sist=0,synlig=false,over=false;
    var stoppet=window.matchMedia('(prefers-reduced-motion:reduce)').matches;
    var pause=rot.querySelector('[data-dognet-pause]');
    function stopp(ja){
      stoppet=ja;
      if(!pause)return;
      pause.classList.toggle('er-pauset',ja);
      var k=ja?'dag.play':'dag.pause',t=typeof window.KVT==='function'?window.KVT(k):'';
      if(t)pause.setAttribute('aria-label',t);
      pause.setAttribute('data-i18n-label',k);
    }
    stopp(stoppet);
    if(pause)pause.addEventListener('click',function(){stopp(!stoppet);});
    function vis(i){
      cur=i;brukt=0;
      steg.forEach(function(s,j){
        if(j===i)s.setAttribute('data-aktiv','');else s.removeAttribute('data-aktiv');
        s.querySelector('[data-dognet-knapp]').setAttribute('aria-expanded',j===i?'true':'false');
        s.style.setProperty('--fremdrift',j<i?'1':'0');
      });
    }
    function rute(t){
      if(synlig&&!over&&!stoppet&&!document.hidden){
        brukt+=Math.min(t-sist,100);
        var p=brukt/varighet;
        steg[cur].style.setProperty('--fremdrift',String(Math.min(p,1)));
        if(p>=1)vis((cur+1)%steg.length);
      }
      sist=t;window.requestAnimationFrame(rute);
    }
    /* Hele panelet kan klikkes, ikke bare stripen øverst. Lenker og bookingknappen inne i panelet
       får gjøre jobben sin. Knappen øverst beholdes for tastatur og skjermleser. */
    steg.forEach(function(s,i){
      s.addEventListener('click',function(e){
        if(e.target.closest('a,[data-book-open]'))return;
        stopp(true);vis(i);s.style.setProperty('--fremdrift','1');
      });
    });
    rot.addEventListener('mouseenter',function(){over=true;});
    rot.addEventListener('mouseleave',function(){over=false;});
    rot.addEventListener('focusin',function(e){if(!e.target.closest('[data-dognet-pause]'))stopp(true);});
    if('IntersectionObserver' in window){
      new IntersectionObserver(function(es){synlig=es[0].isIntersecting;},{threshold:.35}).observe(rot);
    }else{synlig=true;}
    window.requestAnimationFrame(rute);
  });

  /* Karusellene: piler, prikker og tastatur. Sporet scroller allerede uten JS.
     Pilene står på sidene, midt på bildene, og blir borte i hver ende (Viktor 23.11.2026).
     På berøringsskjerm vises «Sveip for å se mer» til gjesten har sveipet, eller i seks sekunder. */
  Array.prototype.forEach.call(document.querySelectorAll('[data-kar]'),function(rot){
    var spor=rot.querySelector('.kar__spor');
    var kort=Array.prototype.slice.call(spor.children);
    var prikker=Array.prototype.slice.call(rot.querySelectorAll('[data-kar-goto]'));
    var pilF=rot.querySelector('[data-kar-prev]'),pilN=rot.querySelector('[data-kar-next]');
    if(kort.length<2){var st=rot.querySelector('.kar__styring');if(st)st.hidden=true;
      if(pilF)pilF.hidden=true;if(pilN)pilN.hidden=true;return;}
    function piler(){
      var b=kort[0].querySelector('.kort__bilde');
      if(b)rot.style.setProperty('--kar-pil-y',(b.offsetHeight/2)+'px');
      var slutt=spor.scrollWidth-spor.clientWidth,ved0=spor.scrollLeft<=4,vedS=spor.scrollLeft>=slutt-4;
      // Har pilen som skjules fokus, flyttes fokus til sporet, så tastaturbrukeren ikke mister plassen.
      if((ved0&&document.activeElement===pilF)||(vedS&&document.activeElement===pilN))spor.focus({preventScroll:true});
      if(pilF)pilF.classList.toggle('is-borte',ved0);
      if(pilN)pilN.classList.toggle('is-borte',vedS);
      var styr=rot.querySelector('.kar__styring');if(styr)styr.hidden=slutt<=4;
    }
    piler();
    window.addEventListener('resize',piler,{passive:true});
    window.addEventListener('load',piler);
    var hint=rot.querySelector('.kar__hint');
    if(hint&&window.matchMedia&&window.matchMedia('(pointer:coarse)').matches){
      var vist=false,borte=false;
      var skjul=function(){if(borte)return;borte=true;hint.classList.remove('is-vist');
        window.setTimeout(function(){hint.hidden=true;},400);};
      var vis=function(){if(vist||borte||spor.scrollWidth<=spor.clientWidth+4)return;vist=true;hint.hidden=false;
        window.requestAnimationFrame(function(){hint.classList.add('is-vist');});window.setTimeout(skjul,6000);};
      spor.addEventListener('touchstart',skjul,{passive:true});
      spor.addEventListener('scroll',function(){if(spor.scrollLeft>10)skjul();},{passive:true});
      if('IntersectionObserver' in window){
        new IntersectionObserver(function(es,o){if(es[0].isIntersecting){vis();o.disconnect();}},{threshold:.6}).observe(spor);
      }else{vis();}
    }
    /* Pilene regner ut neste kort fra der sporet faktisk står, ikke fra prikkene. Med fire kort synlig på PC
       kan de siste kortene ikke stå først i sporet, og da hoppet «forrige» før enten ingen steder eller feil vei. */
    function venstre(i){return kort[i].offsetLeft-kort[0].offsetLeft;}
    function maks(){return Math.max(0,spor.scrollWidth-spor.clientWidth);}
    function til(x){spor.scrollTo({left:Math.max(0,Math.min(x,maks())),behavior:'smooth'});}
    function forrige(){var x=spor.scrollLeft,m=0;for(var i=0;i<kort.length;i++){if(venstre(i)<x-4)m=i;}til(venstre(m));}
    function neste(){var x=spor.scrollLeft;for(var i=0;i<kort.length;i++){if(venstre(i)>x+4){til(venstre(i));return;}}}
    function aktiv(){
      var x=spor.scrollLeft;if(x<=4)return 0;if(x>=maks()-4)return kort.length-1;
      var b=0,bd=Infinity;kort.forEach(function(k,i){var d=Math.abs(venstre(i)-x);if(d<bd){bd=d;b=i;}});return b;
    }
    function mark(i){prikker.forEach(function(d,j){
      if(j===i)d.setAttribute('aria-current','true');else d.removeAttribute('aria-current');});}
    if(pilF)pilF.addEventListener('click',forrige);
    if(pilN)pilN.addEventListener('click',neste);
    prikker.forEach(function(d,i){d.addEventListener('click',function(){til(venstre(i));mark(i);});});
    var t;
    spor.addEventListener('scroll',function(){
      window.clearTimeout(t);
      t=window.setTimeout(function(){piler();mark(aktiv());},90);
    },{passive:true});
    spor.addEventListener('keydown',function(e){
      if(e.key==='ArrowRight'){e.preventDefault();neste();}
      else if(e.key==='ArrowLeft'){e.preventDefault();forrige();}
    });
    mark(0);
  });

  /* ---------- Søk i spørsmålene (/sporsmal/) ----------
     Filtrerer <details>-radene mens gjesten skriver. Søkestrengen i data-sok inneholder
     spørsmål og svar på begge språk pluss synonymer fra faq.SOKEORD, så «hund», «dog» og
     «hundevennlig» treffer det samme. Æ, ø og å foldes ned, slik at «apent» finner «åpent».
     Uten JavaScript står alle spørsmålene åpne for filtrering, som før. */
  (function(){
    var rot=document.querySelector('[data-faq-sok]');
    if(!rot)return;
    var felt=rot.querySelector('input');
    var tomKnapp=rot.querySelector('[data-faq-tom]');
    var status=rot.querySelector('[data-faq-status]');
    var seksjon=document.getElementById('faq');
    var tomt=document.querySelector('[data-faq-tomt]');
    var rader=[].slice.call(document.querySelectorAll('.faq__item[data-sok]'));
    var grupper=[].slice.call(document.querySelectorAll('.faq-gruppe'));
    if(!felt||!rader.length)return;

    function flat(s){
      return String(s).toLowerCase()
        .replace(/[æä]/g,'ae').replace(/[øö]/g,'o').replace(/å/g,'a')
        .replace(/[éèê]/g,'e').replace(/[^a-z0-9 ]+/g,' ')
        .replace(/\s+/g,' ').trim();
    }
    function ordliste(s){var o=flat(s);return o?o.split(' '):[];}
    rader.forEach(function(r){
      /* Den synlige teksten tas med, så søket finner det Kverneriet har skrevet om i Sanity */
      var q=r.querySelector('.faq__q'),a=r.querySelector('.faq__a');
      r.kvSterk=ordliste((r.getAttribute('data-sok')||'')+' '+(q?q.textContent:''));        /* spørsmål + synonymer */
      r.kvSvak=ordliste((r.getAttribute('data-sok-tekst')||'')+' '+(a?a.textContent:''));   /* selve svaret */
    });
    /* Sterkt lag godtar ordstart, svakt lag krever hele ord. Ellers finner «hund»
       også «hundrevis», og «bar» finner «barnemeny». */
    function treffer(r,o){
      var i;
      for(i=0;i<r.kvSterk.length;i++)if(r.kvSterk[i].lastIndexOf(o,0)===0)return true;
      for(i=0;i<r.kvSvak.length;i++)if(r.kvSvak[i]===o)return true;
      return false;
    }

    var apnet=[];
    function lukkApnede(){apnet.forEach(function(r){r.open=false;});apnet=[];}

    function kjor(){
      var raa=felt.value||'';
      if(tomKnapp)tomKnapp.hidden=!raa;
      var q=flat(raa);
      if(!q){
        lukkApnede();
        rader.forEach(function(r){r.hidden=false;});
        grupper.forEach(function(g){g.hidden=false;});
        if(seksjon)seksjon.classList.remove('is-sok');
        if(tomt)tomt.hidden=true;
        if(status)status.textContent='';
        return;
      }
      var ord=q.split(' ');
      var treff=0;
      lukkApnede();
      rader.forEach(function(r){
        var ok=ord.every(function(o){return treffer(r,o);});
        r.hidden=!ok;
        if(ok){treff++;if(!r.open){r.open=true;apnet.push(r);}}
      });
      grupper.forEach(function(g){g.hidden=!g.querySelector('.faq__item:not([hidden])');});
      if(seksjon)seksjon.classList.add('is-sok');
      if(tomt)tomt.hidden=treff>0;
      if(status){
        var mal=(window.KVT&&window.KVT('faq.sokTreff'))||'';
        status.textContent=treff&&mal?mal.split('{n}').join(treff).split('{m}').join(rader.length):'';
      }
    }

    var timer=null;
    felt.addEventListener('input',function(){clearTimeout(timer);timer=setTimeout(kjor,120);});
    felt.addEventListener('keydown',function(e){
      if(e.key==='Escape'){felt.value='';kjor();}
      else if(e.key==='Enter')e.preventDefault();
    });
    if(tomKnapp)tomKnapp.addEventListener('click',function(){felt.value='';kjor();felt.focus();});
    document.addEventListener('kv:lang',function(){if(felt.value)kjor();});
  })();

  /* Apply the stored language once the DOM is in place */
  applyLang(LANG);

  /* «Rediger på siden» i Sanity Studio: redigering.js lastes bare når siden vises i en ramme inne i Studio.
     Første side kjennes igjen på adressen til Studio blant rammene rundt (ancestorOrigins, eller referrer i Firefox).
     Studio ligger selv inne i Sanitys dashbord på www.sanity.io, så alle rammene sjekkes, ikke bare den øverste.
     Går man videre til en annen side inne i rammen, husker sessionStorage at vi er i Studio.
     localhost:3333 (Studio lokalt) godtas bare når siden selv kjører lokalt. */
  (function(){
    try{
      if(window.self===window.top)return;
      var lokal=/^(localhost|127\.0\.0\.1)$/.test(location.hostname);
      var erStudio=function(o){return /^https:\/\/kverneriet\.sanity\.studio(\/|$)/.test(o||'')||(lokal&&/^http:\/\/localhost:3333(\/|$)/.test(o||''));};
      var studio=false,a=location.ancestorOrigins;
      if(a&&a.length){for(var i=0;i<a.length;i++){if(erStudio(a[i]))studio=true;}}
      else studio=erStudio(document.referrer);
      var husket=false;try{husket=sessionStorage.getItem('kv-studio')==='1';}catch(e){}
      if(!studio&&!husket)return;
      try{sessionStorage.setItem('kv-studio','1');}catch(e){}
      var v=(document.currentScript&&/[?&]v=([0-9a-f]+)/.exec(document.currentScript.src)||[])[1]||'';
      var s=document.createElement('script');s.type='module';s.src='/redigering.js'+(v?'?v='+v:'');
      document.head.appendChild(s);
    }catch(e){}
  })();
})();
