(function(){
"use strict";
var NAV=window.NAV||{pages:[],chapters:[],concepts:{}};
var doc=document, root=doc.documentElement, body=doc.body;
var BOOK=window.BOOK||{id:"book",short:"Book",title:"Book",subtitle:"",credit:""};
function lsKey(k){return k==="prefs"?"lib:prefs":"lib:"+BOOK.id+":"+k}
var LS={get:function(k,d){try{var v=localStorage.getItem(lsKey(k));return v===null?d:JSON.parse(v)}catch(e){return d}},
        set:function(k,v){try{localStorage.setItem(lsKey(k),JSON.stringify(v))}catch(e){}}};
var here=(location.pathname.split("/").pop()||"index.html");
if(!/\.html$/.test(here)) here="index.html";
function byFile(f){for(var i=0;i<NAV.pages.length;i++)if(NAV.pages[i].file===f)return NAV.pages[i];return null}
var page=byFile(here);
function el(tag,attrs,html){var e=doc.createElement(tag);if(attrs)for(var k in attrs){if(k==="class")e.className=attrs[k];else e.setAttribute(k,attrs[k])}if(html!=null)e.innerHTML=html;return e}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function sv(d,vb){return '<svg viewBox="'+(vb||"0 0 24 24")+'" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'+d+'</svg>'}
var I={
 lib:sv('<path d="M4 19.5V5a2 2 0 0 1 2-2h3v18H6a2 2 0 0 1-2-1.5z"/><path d="M9 3h4v18H9"/><path d="m14.5 4.2 3.9-1 3.1 16.6-3.9 1z"/>'),
 menu:sv('<path d="M4 6h16M4 12h16M4 18h16"/>'),
 search:sv('<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>'),
 sun:sv('<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>'),
 moon:sv('<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>'),
 gear:sv('<path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/>'),
 chev:sv('<path d="m4.5 2.5 3.5 3.5-3.5 3.5"/>',"0 0 12 12"),
 home:sv('<path d="m3 10 9-7 9 7v10a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>'),
 book:sv('<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5z"/><path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"/>'),
 bolt:sv('<path d="M13 2 3 14h9l-1 8 10-12h-9z"/>'),
 list:sv('<path d="M9 6h11M9 12h11M9 18h11"/><path d="m3.5 6 1 1 2-2M3.5 12l1 1 2-2M3.5 18l1 1 2-2"/>'),
 check:sv('<path d="M3.5 8.5 6.5 11.5 12.5 5"/>',"0 0 16 16"),
 up:sv('<path d="M12 19V5M5 12l7-7 7 7"/>'),
 bulb:sv('<path d="M9 18h6M10 22h4M12 2a7 7 0 0 0-4 12.7V17h8v-2.3A7 7 0 0 0 12 2z"/>'),
 help:sv('<circle cx="12" cy="12" r="9"/><path d="M9.5 9a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1 1-1 1.7M12 17h.01"/>'),
 cog:sv('<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.2 4.2l2.1 2.1M17.7 17.7l2.1 2.1M2 12h3M19 12h3M4.2 19.8l2.1-2.1M17.7 6.3l2.1-2.1"/>'),
 target:sv('<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>'),
 alert:sv('<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0zM12 9v4M12 17h.01"/>'),
 star:sv('<path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8-6.2-3.2L5.8 21 7 14.2 2 9.3l6.9-1z"/>'),
 note:sv('<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6M8 13h8M8 17h5"/>'),
 flask:sv('<path d="M9 3h6M10 3v6L4.5 18.5A1.7 1.7 0 0 0 6 21h12a1.7 1.7 0 0 0 1.5-2.5L14 9V3"/><path d="M7 15h10"/>')
};

/* ---------- appearance ---------- */
var DEF={theme:null,accent:"indigo",font:"sans",fs:17,width:"medium"};
var prefs=Object.assign({},DEF,LS.get("prefs",{}));
function applyPrefs(){
  var t=prefs.theme||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light");
  root.setAttribute("data-theme",t);root.setAttribute("data-accent",prefs.accent);root.setAttribute("data-font",prefs.font);root.setAttribute("data-width",prefs.width);
  root.style.setProperty("--fs",prefs.fs+"px");
  var tb=doc.getElementById("theme-btn");if(tb)tb.innerHTML=t==="dark"?I.sun:I.moon;
  LS.set("prefs",prefs);syncSettings();
}

/* ---------- chrome ---------- */
var header=el("header",{class:"site-header"});
header.innerHTML='<button class="icon-btn menu-btn" id="menu-btn" aria-label="Toggle navigation">'+I.menu+'</button>'+
 '<a class="lib-link" href="../index.html" title="Back to the library" aria-label="Back to the library">'+I.lib+'<span>Library</span></a><a class="brand" href="index.html"><img class="brand-cover" src="assets/cover.jpg" alt="" width="26" height="34"><span class="brand-text">'+esc(BOOK.title)+'<small>'+esc(BOOK.subtitle)+'</small></span></a>'+
 '<span class="header-spacer"></span>'+
 '<button class="search-trigger" id="search-btn" aria-label="Search">'+I.search+'<span>Search the book…</span><kbd>/</kbd></button>'+
 '<button class="icon-btn" id="theme-btn" aria-label="Toggle dark mode"></button>'+
 '<button class="icon-btn" id="settings-btn" aria-label="Appearance settings">'+I.gear+'</button>';
var progress=el("div",{class:"progress-bar"});
var main=doc.querySelector("main");
var article=main.querySelector(".doc");
var layout=el("div",{class:"layout"});
var sidebar=el("nav",{class:"sidebar","aria-label":"Book navigation"});
var toc=el("aside",{class:"toc","aria-label":"On this page"});
main.classList.add("main");
body.insertBefore(header,body.firstChild);body.insertBefore(progress,header.nextSibling);
main.parentNode.insertBefore(layout,main);layout.appendChild(sidebar);layout.appendChild(main);layout.appendChild(toc);

/* sidebar */
var read=LS.get("read",{});
function navLink(f,ic,t){return '<a class="nav-link'+(here===f?" active":"")+'" href="'+f+'">'+ic+'<span>'+t+'</span></a>'}
function buildSidebar(){
  var h='<div class="side-links">'+navLink("index.html",I.home,"Home")+navLink("glossary.html",I.book,"Glossary")+navLink("revision.html",I.bolt,"Quick revision")+navLink("search.html",I.search,"Full-text search")+navLink("coverage.html",I.list,"Coverage checklist")+'</div><div class="side-label">Chapters</div>';
  NAV.chapters.forEach(function(c){
    var inCh=page&&page.chapter===c.n;
    h+='<div class="chap'+(inCh?" open":"")+'"><div class="chap-head"><button class="chap-toggle" aria-label="Expand chapter '+c.n+'">'+I.chev+'</button>'+
      '<a class="nav-link'+(here===c.file?" active":"")+'" href="'+c.file+'"><span class="chap-num">'+c.n+'</span><span>'+esc(c.title)+'</span>'+(read[c.file]?'<span class="done-dot">'+I.check+'</span>':'')+'</a></div><div class="chap-body">';
    c.sections.forEach(function(f){var p=byFile(f);if(!p)return;
      h+='<a class="nav-link'+(here===f?" active":"")+'" href="'+f+'"><span>'+esc(p.title)+'</span>'+(read[f]?'<span class="done-dot">'+I.check+'</span>':'')+'</a>';
      if(here===f&&p.subs&&p.subs.length){h+='<div class="sub-list">';p.subs.forEach(function(s){h+='<a href="#'+s.id+'">'+esc(s.title)+'</a>'});h+='</div>'}
    });
    h+='</div></div>';
  });
  sidebar.innerHTML=h;
  sidebar.querySelectorAll(".chap-toggle").forEach(function(b){b.onclick=function(){b.closest(".chap").classList.toggle("open")}});
}
buildSidebar();
(function(){var y=null;try{y=sessionStorage.getItem("ddia-sb")}catch(e){}
  var act=sidebar.querySelector(".nav-link.active");if(y!=null)sidebar.scrollTop=+y;
  if(act){var r=act.getBoundingClientRect(),sr=sidebar.getBoundingClientRect();if(r.top<sr.top||r.bottom>sr.bottom)sidebar.scrollTop+=r.top-sr.top-sr.height/3}})();
sidebar.addEventListener("click",function(e){if(e.target.closest("a")){try{sessionStorage.setItem("ddia-sb",sidebar.scrollTop)}catch(x){}body.classList.remove("nav-open")}});
doc.getElementById("menu-btn").onclick=function(){body.classList.toggle("nav-open")};

/* breadcrumbs, prev/next, mark read */
if(article&&page){
  var bc='<a href="index.html">Home</a>';
  if(page.chapter){var ch=NAV.chapters[page.chapter-1];
    if(page.kind==="section")bc+='<span class="sep">/</span><a href="'+ch.file+'">Ch. '+ch.n+' · '+esc(ch.title)+'</a><span class="sep">/</span><span class="cur">'+esc(page.title)+'</span>';
    else bc+='<span class="sep">/</span><span class="cur">Ch. '+ch.n+' · '+esc(ch.title)+'</span>';
  } else if(here!=="index.html") bc+='<span class="sep">/</span><span class="cur">'+esc(page.title)+'</span>';
  if(here!=="index.html")article.insertBefore(el("div",{class:"breadcrumbs"},bc),article.firstChild);
  var idx=NAV.pages.indexOf(page),prev=NAV.pages[idx-1],next=NAV.pages[idx+1];
  if(page.kind==="section"||page.kind==="chapter"){
    var mr=el("div",{class:"mark-read"}),mb2=el("button",{type:"button"});mr.appendChild(mb2);
    var paint=function(){var d=!!read[here];mb2.className=d?"done":"";mb2.innerHTML=I.check+(d?"Marked as read":"Mark this page as read")};
    mb2.onclick=function(){read=LS.get("read",{});if(read[here])delete read[here];else read[here]=Date.now();LS.set("read",read);paint();buildSidebar()};paint();
    article.appendChild(mr);
    LS.set("last",{file:here,title:page.label||page.title,t:Date.now()});
  }
  var pg=el("nav",{class:"pager","aria-label":"Previous and next"}),ph="";
  if(prev)ph+='<a class="prev" href="'+prev.file+'"><small>← Previous</small><span>'+esc(prev.label||prev.title)+'</span></a>';
  if(next)ph+='<a class="next" href="'+next.file+'"><small>Next →</small><span>'+esc(next.label||next.title)+'</span></a>';
  pg.innerHTML=ph;article.appendChild(pg);
  article.appendChild(el("footer",{class:"site-footer"},BOOK.credit));
}

/* headings: anchors + TOC */
var heads=[];
if(article){
  article.querySelectorAll("h2,h3").forEach(function(h){
    if(h.closest(".example,details,.takeaways,.block,.revision .card,.ch-card,.hero"))return;
    if(!h.id)h.id=h.textContent.toLowerCase().replace(/[^a-z0-9]+/g,"-").replace(/^-|-$/g,"");
    heads.push(h)});
}
heads.forEach(function(h){h.appendChild(el("a",{class:"anchor",href:"#"+h.id,"aria-label":"Link to this section"},"#"))});
if(heads.length>1&&!body.classList.contains("no-toc")){
  var th='<div class="toc-title">On this page</div>';
  heads.forEach(function(h){th+='<a class="'+h.tagName.toLowerCase()+(h.getAttribute("data-prio")?" p-"+h.getAttribute("data-prio"):"")+'" href="#'+h.id+'">'+esc(h.textContent.replace(/#$/,""))+'</a>'});
  th+='<div class="toc-actions"><button id="tt-top">'+I.up+'Back to top</button><button id="tt-search">'+I.search+'Search</button></div>';
  toc.innerHTML=th;doc.getElementById("tt-top").onclick=function(){scrollTo({top:0})};doc.getElementById("tt-search").onclick=function(){openSearch()};
} else body.classList.add("no-toc");
var tocLinks=toc.querySelectorAll("a[href^='#']");

/* scroll: progress, scrollspy, back-to-top, position memory */
var toTop=el("button",{class:"to-top","aria-label":"Back to top"},I.up);toTop.onclick=function(){scrollTo({top:0})};body.appendChild(toTop);
var ticking=false;
function onScroll(){
  var st=scrollY,max=root.scrollHeight-innerHeight;
  progress.style.width=(max>0?Math.min(100,st/max*100):0)+"%";
  toTop.classList.toggle("show",st>700);
  var cur=null;for(var i=0;i<heads.length;i++){if(heads[i].getBoundingClientRect().top<130)cur=heads[i];else break}
  tocLinks.forEach(function(a){a.classList.toggle("active",!!cur&&a.getAttribute("href")==="#"+cur.id)});
  ticking=false;
}
addEventListener("scroll",function(){if(!ticking){ticking=true;requestAnimationFrame(onScroll)}},{passive:true});
var saveT;addEventListener("scroll",function(){clearTimeout(saveT);saveT=setTimeout(function(){var pos=LS.get("pos",{});pos[here]=Math.round(scrollY);LS.set("pos",pos)},300)},{passive:true});
onScroll();

/* ---------- cross references: preview tooltip + "back to where I was" ---------- */
var tip=el("div",{class:"xref-tip"});body.appendChild(tip);
function conceptFor(a){var k=a.getAttribute("data-key");return k&&NAV.concepts[k]?NAV.concepts[k]:null}
doc.querySelectorAll("a.xref").forEach(function(a){
  a.addEventListener("mouseenter",function(){var c=conceptFor(a);if(!c)return;
    tip.innerHTML="<b>"+esc(c.label)+"</b>"+(c.def?esc(c.def):"")+"<small>"+esc(c.where||"")+" →</small>";
    var r=a.getBoundingClientRect();tip.style.left=Math.max(10,Math.min(r.left+scrollX,scrollX+innerWidth-360))+"px";tip.style.top=(r.bottom+scrollY+8)+"px";tip.classList.add("show")});
  a.addEventListener("mouseleave",function(){tip.classList.remove("show")});
});
function ss(k,v){try{if(v===undefined)return sessionStorage.getItem(k);if(v===null)sessionStorage.removeItem(k);else sessionStorage.setItem(k,v)}catch(e){return null}}
doc.addEventListener("click",function(e){
  var a=e.target.closest("a.xref");if(!a||e.metaKey||e.ctrlKey||e.shiftKey)return;
  var href=a.getAttribute("href")||"";
  ss("ddia-return",JSON.stringify({url:here,y:Math.round(scrollY),title:(page&&(page.label||page.title))||doc.title,target:href.split("#")[0]||here}));
});
var ret=null;try{ret=JSON.parse(ss("ddia-return")||"null")}catch(e){}
if(ret&&ret.target===here){
  var pill=el("div",{class:"return-pill",role:"status"});
  pill.innerHTML='<span aria-hidden="true">↩</span><a href="'+esc(ret.url)+'">Back to: '+esc(ret.title)+'</a><button aria-label="Dismiss">×</button>';
  body.appendChild(pill);setTimeout(function(){pill.classList.add("show")},250);
  pill.querySelector("a").onclick=function(ev){ev.preventDefault();ss("ddia-restore",JSON.stringify({url:ret.url,y:ret.y}));ss("ddia-return",null);location.href=ret.url};
  pill.querySelector("button").onclick=function(){pill.classList.remove("show");ss("ddia-return",null)};
}
var rs=null;try{rs=JSON.parse(ss("ddia-restore")||"null")}catch(e){}
if(rs&&rs.url===here){ss("ddia-restore",null);root.style.scrollBehavior="auto";setTimeout(function(){scrollTo(0,rs.y);root.style.scrollBehavior=""},40)}
else if(!location.hash&&/[?&]resume=1/.test(location.search)){var pp=LS.get("pos",{})[here];if(pp)setTimeout(function(){root.style.scrollBehavior="auto";scrollTo(0,pp);root.style.scrollBehavior=""},40)}


addEventListener("load",function(){setTimeout(function(){root.classList.add("smooth")},5200)});
/* keep #hash target in place while images above it load */
if(location.hash&&location.hash.length>1){var tgt=null;try{tgt=doc.getElementById(decodeURIComponent(location.hash.slice(1)))}catch(e){}
  if(tgt){var userMoved=false,stopAt=Date.now()+5000;["wheel","touchstart","keydown"].forEach(function(ev){addEventListener(ev,function(){userMoved=true},{passive:true,once:true})});
    var fix=function(){if(!userMoved&&Date.now()<stopAt)tgt.scrollIntoView()};
    doc.querySelectorAll("img").forEach(function(im){if(!im.complete)im.addEventListener("load",fix)});addEventListener("load",fix);setTimeout(fix,60)}}

/* highlight search term (?hl=) */
var hl=(location.search.match(/[?&]hl=([^&]+)/)||[])[1];
if(hl&&article){hl=decodeURIComponent(hl).toLowerCase();var start=location.hash?doc.getElementById(location.hash.slice(1)):null;
  var w=doc.createTreeWalker(article,NodeFilter.SHOW_TEXT,null),n,found=null,began=!start;
  while((n=w.nextNode())){if(!began){if(start.contains(n)||(start.compareDocumentPosition(n)&4))began=true;else continue}
    if(n.parentNode.closest("script,style,.breadcrumbs,.anchor,svg"))continue;var i=n.nodeValue.toLowerCase().indexOf(hl);if(i>-1){found={n:n,i:i};break}}
  if(found){var rg=doc.createRange();rg.setStart(found.n,found.i);rg.setEnd(found.n,found.i+hl.length);var mk=el("mark",{class:"hl-term"});rg.surroundContents(mk);setTimeout(function(){mk.scrollIntoView({block:"center"})},80)}}

/* ---------- code blocks: light syntax colouring + copy ---------- */
var KW="select|from|where|and|or|not|insert|into|values|update|set|delete|create|table|index|on|join|left|right|inner|outer|group|by|order|having|as|with|recursive|union|all|distinct|limit|begin|commit|rollback|transaction|primary|key|references|foreign|unique|null|is|in|exists|case|when|then|else|end|for|share|returning|default|serial|text|int|integer|bigint|varchar|boolean|timestamp|function|return|var|let|const|if|while|do|new|class|def|import|async|await|yield|lambda|try|catch|except|finally|raise|throw|true|false|none|match|merge|optional|prefix|message|repeated|required|record|type|fields|string|long|map|array|enum|struct|schema|lock|level|isolation|read|committed|serializable|repeatable|abort|of|returns|language|view|materialized|refresh|using|partition|range|hash|alter|add|column|syntax|package|int32|int64|bytes";
var KWSET={};KW.split("|").forEach(function(k){KWSET[k]=1});
function colour(code,lang){
  var src=code.textContent,out="",m;
  var cm=/^(bash|sh|shell|python|py|yaml|conf|ruby)$/.test(lang)?"#":(/^(sql|cypher|datalog)$/.test(lang)?"--":"//");
  var re=/(\/\*[\s\S]*?\*\/|--[^\n]*|\/\/[^\n]*|#[^\n]*|"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*'|\b\d+(?:\.\d+)?\b|[A-Za-z_][\w$]*|\s+|[\s\S])/g;
  while((m=re.exec(src))){var t=m[0];
    if(t.indexOf("/*")===0||t.indexOf(cm)===0){out+='<span class="tk-c">'+esc(t)+'</span>';continue}
    if(t.length>1&&(t.indexOf("--")===0||t.indexOf("//")===0||t.charAt(0)==="#")){out+=esc(t.charAt(0));re.lastIndex=m.index+1;continue}
    var c=t.charAt(0);
    if(c==='"'||c==="'")out+='<span class="tk-s">'+esc(t)+'</span>';
    else if(/\d/.test(c))out+='<span class="tk-n">'+t+'</span>';
    else if(/[A-Za-z_]/.test(c)){
      if(KWSET[t.toLowerCase()]&&(lang==="sql"||lang==="cypher"||t===t.toLowerCase()||t===t.toUpperCase()))out+='<span class="tk-k">'+t+'</span>';
      else if(src.charAt(m.index+t.length)==="(")out+='<span class="tk-f">'+t+'</span>';
      else if(/^[A-Z][a-z]/.test(t)&&lang!=="sql")out+='<span class="tk-t">'+t+'</span>';
      else out+=esc(t)}
    else if(/[{}()\[\];,.:=<>+\-*\/|&!?@$%^~]/.test(c))out+='<span class="tk-p">'+esc(t)+'</span>';
    else out+=esc(t);
  }
  code.innerHTML=out;
}
if(article)article.querySelectorAll("pre").forEach(function(pre){
  if(pre.closest(".code"))return;var code=pre.querySelector("code")||pre;
  var lang=(((code.className||"")+" "+(pre.className||"")).match(/lang(?:uage)?-(\w+)/)||[])[1]||pre.getAttribute("data-lang")||"";
  lang=lang.toLowerCase();if(lang&&lang!=="text")colour(code,lang);
  var wrap=el("div",{class:"code"});var head=el("div",{class:"code-head"},'<span class="dots"><i></i><i></i><i></i></span><span>'+esc(pre.getAttribute("data-title")||(lang?lang.toUpperCase():"TEXT"))+'</span><button class="copy" type="button">Copy</button>');
  pre.parentNode.insertBefore(wrap,pre);wrap.appendChild(head);wrap.appendChild(pre);
  head.querySelector(".copy").onclick=function(){var b=this,t=code.textContent;
    var done=function(){b.textContent="Copied!";setTimeout(function(){b.textContent="Copy"},1400)};
    if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(done,function(){});else{var ta=el("textarea");ta.value=t;body.appendChild(ta);ta.select();try{doc.execCommand("copy")}catch(x){}ta.remove();done()}};
});

/* tables, block labels, examples, figures lightbox */
if(article){
  article.querySelectorAll("table").forEach(function(t){if(!t.parentNode.classList.contains("table-wrap")){var w=el("div",{class:"table-wrap"});t.parentNode.insertBefore(w,t);w.appendChild(t)}});
  var LBL={what:[I.target,"What is it?"],why:[I.help,"Why is it needed?"],how:[I.cog,"How does it work?"],when:[I.check,"When to use it"],note:[I.note,"Note"],tip:[I.bulb,"Tip"],warn:[I.alert,"Watch out"],danger:[I.alert,"Pitfall"],key:[I.star,"Key idea"],definition:[I.book,"Definition"]};
  article.querySelectorAll(".block").forEach(function(b){if(b.querySelector(":scope>.block-label"))return;for(var k in LBL){if(b.classList.contains(k)){b.insertBefore(el("div",{class:"block-label"},LBL[k][0]+esc(b.getAttribute("data-label")||LBL[k][1])),b.firstChild);break}}});
  article.querySelectorAll(".example").forEach(function(x){if(x.querySelector(":scope>.example-head"))return;var book=x.classList.contains("book");
    var hd=el("div",{class:"example-head"},I.flask+"<span>"+esc(x.getAttribute("data-title")||"Example")+'</span><span class="src-badge">'+(book?"From the book":"Illustrative example")+"</span>");
    var bd=el("div",{class:"example-body"});while(x.firstChild)bd.appendChild(x.firstChild);x.appendChild(hd);x.appendChild(bd)});
  article.querySelectorAll(".takeaways").forEach(function(x){if(!x.querySelector(".block-label,h4"))x.insertBefore(el("div",{class:"block-label"},I.star+"Key takeaways"),x.firstChild)});
  var lb=el("div",{class:"lightbox",role:"dialog","aria-label":"Enlarged figure"});body.appendChild(lb);
  var closeLb=function(){lb.classList.remove("show");lb.innerHTML=""};
  lb.onclick=function(e){if(e.target===lb||e.target.closest(".lb-close")||e.target.tagName==="IMG")closeLb()};
  addEventListener("keydown",function(e){if(e.key==="Escape")closeLb()});
  var zoomIc=sv('<path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7"/>');
  var openFig=function(fig){var im=fig.querySelector(".fig-frame img"),svgEl=fig.querySelector("svg.dg");
    lb.innerHTML='<button class="lb-close" aria-label="Close">×</button>';
    if(im){var i2=el("img",{src:im.src,alt:im.alt});lb.appendChild(i2)}
    else if(svgEl){var box=el("div",{class:"lb-svg"});box.appendChild(svgEl.cloneNode(true));lb.appendChild(box)}
    lb.classList.add("show")};
  article.querySelectorAll("figure.book-fig,figure.diagram").forEach(function(f){
    var s=f.querySelector("svg.dg");if(s&&s.viewBox&&s.viewBox.baseVal)s.style.setProperty("--vbw",s.viewBox.baseVal.width||720);
    if(!f.querySelector("svg.dg")&&!f.querySelector(".fig-frame img"))return;
    var b=el("button",{class:"zoom-btn",type:"button","aria-label":"Enlarge figure"},zoomIc+"Enlarge");b.onclick=function(e){e.stopPropagation();openFig(f)};f.insertBefore(b,f.firstChild);
    var fr=f.querySelector(".fig-frame");if(fr)fr.onclick=function(){openFig(f)};
  });
}

/* ---------- settings panel ---------- */
var ACC={indigo:"hsl(243 75% 58%)",blue:"hsl(217 88% 52%)",teal:"hsl(173 80% 36%)",green:"hsl(150 65% 36%)",violet:"hsl(268 70% 58%)",rose:"hsl(345 75% 52%)",amber:"hsl(28 90% 48%)"};
var sp=el("div",{class:"settings",role:"dialog","aria-label":"Appearance settings"}),sw="";
for(var a in ACC)sw+='<button data-acc="'+a+'" style="background:'+ACC[a]+'" aria-label="'+a+' accent" title="'+a+'"></button>';
sp.innerHTML='<h3>Appearance</h3>'+
 '<div class="set-row"><span class="lbl">Theme</span><div class="seg" data-k="theme"><button data-v="light">Light</button><button data-v="sepia">Sepia</button><button data-v="dark">Dark</button><button data-v="">Auto</button></div></div>'+
 '<div class="set-row"><span class="lbl">Accent color</span><div class="swatches">'+sw+'</div></div>'+
 '<div class="set-row"><span class="lbl">Typeface</span><div class="seg" data-k="font"><button data-v="sans">Sans</button><button data-v="serif">Serif</button><button data-v="rounded">Rounded</button></div></div>'+
 '<div class="set-row"><label for="fs-range">Font size</label><div class="range-row"><span style="font-size:12px">A</span><input id="fs-range" type="range" min="14" max="22" step="1"><span style="font-size:18px">A</span><output id="fs-out"></output></div></div>'+
 '<div class="set-row"><span class="lbl">Reading width</span><div class="seg" data-k="width"><button data-v="narrow">Narrow</button><button data-v="medium">Comfort</button><button data-v="wide">Wide</button></div></div>'+
 '<button class="reset" type="button">Reset to defaults</button>';
body.appendChild(sp);
function syncSettings(){
  sp.querySelectorAll(".seg").forEach(function(s){var k=s.getAttribute("data-k");s.querySelectorAll("button").forEach(function(b){b.classList.toggle("on",(prefs[k]||"")===b.getAttribute("data-v"))})});
  sp.querySelectorAll("[data-acc]").forEach(function(b){b.classList.toggle("on",b.getAttribute("data-acc")===prefs.accent)});
  var r=doc.getElementById("fs-range");if(r){r.value=prefs.fs;doc.getElementById("fs-out").textContent=prefs.fs+"px"}
}
sp.querySelectorAll(".seg button").forEach(function(b){b.onclick=function(){var k=b.parentNode.getAttribute("data-k"),v=b.getAttribute("data-v");prefs[k]=v||(k==="theme"?null:DEF[k]);applyPrefs()}});
sp.querySelectorAll("[data-acc]").forEach(function(b){b.onclick=function(){prefs.accent=b.getAttribute("data-acc");applyPrefs()}});
doc.getElementById("fs-range").oninput=function(){prefs.fs=+this.value;applyPrefs()};
sp.querySelector(".reset").onclick=function(){prefs=Object.assign({},DEF);applyPrefs()};
doc.getElementById("settings-btn").onclick=function(e){e.stopPropagation();sp.classList.toggle("show")};
doc.addEventListener("click",function(e){if(!sp.contains(e.target)&&!e.target.closest("#settings-btn"))sp.classList.remove("show")});
doc.getElementById("theme-btn").onclick=function(){prefs.theme=root.getAttribute("data-theme")==="dark"?"light":"dark";applyPrefs()};
try{matchMedia("(prefers-color-scheme: dark)").addEventListener("change",function(){if(!prefs.theme)applyPrefs()})}catch(e){}
applyPrefs();

/* ---------- search ---------- */
var IDX=window.SEARCH_FULL||window.SEARCH||[];
var full=!!window.SEARCH_FULL;
var mbk=el("div",{class:"modal-back"});
mbk.innerHTML='<div class="search-box" role="dialog" aria-label="Search"><div class="search-input-row">'+I.search+'<input id="q" type="search" placeholder="Search chapters, topics, terms… (e.g. “write skew”, “LSM”)" autocomplete="off" spellcheck="false"><kbd>esc</kbd></div>'+
 '<div class="search-filters"><button data-f="" class="on">All</button><button data-f="page">Chapters</button><button data-f="section">Sections</button><button data-f="concept">Concepts</button><button data-f="glossary">Glossary</button><button data-f="figure">Figures</button></div>'+
 '<div class="search-results" id="sr"></div><div class="search-foot"><span><kbd>↑</kbd> <kbd>↓</kbd> navigate</span><span><kbd>↵</kbd> open</span>'+(full?'<span>Full-text index</span>':'<a id="fulltext" href="search.html">Search full text of every paragraph →</a>')+'</div></div>';
body.appendChild(mbk);
var q=mbk.querySelector("#q"),srBox=mbk.querySelector("#sr"),filt="",sel=0,results=[];
function openSearch(v){mbk.classList.add("show");if(typeof v==="string")q.value=v;q.focus();q.select();run()}
function closeSearch(){mbk.classList.remove("show")}
doc.getElementById("search-btn").onclick=function(){openSearch()};
mbk.addEventListener("click",function(e){if(e.target===mbk)closeSearch()});
mbk.querySelectorAll(".search-filters button").forEach(function(b){b.onclick=function(){filt=b.getAttribute("data-f");mbk.querySelectorAll(".search-filters button").forEach(function(x){x.classList.toggle("on",x===b)});run();q.focus()}});
doc.addEventListener("keydown",function(e){
  var tag=(e.target.tagName||"").toLowerCase();
  if((e.key==="/"&&tag!=="input"&&tag!=="textarea")||((e.key||"").toLowerCase()==="k"&&(e.metaKey||e.ctrlKey))){e.preventDefault();openSearch()}
  else if(e.key==="Escape"){closeSearch();sp.classList.remove("show");body.classList.remove("nav-open")}
});
function norm(s){return s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"")}
function run(){
  var raw=q.value.trim(),qs=norm(raw),ft=doc.getElementById("fulltext");
  if(ft)ft.href="search.html"+(raw?"?q="+encodeURIComponent(raw):"");
  if(!qs){results=[];srBox.innerHTML='<div class="search-empty">Type to search '+NAV.pages.length+' pages, '+Object.keys(NAV.concepts).length+' linked concepts, the glossary and all figures.</div>';return}
  var terms=qs.split(/\s+/).filter(Boolean),out=[];
  for(var i=0;i<IDX.length;i++){var d=IDX[i];if(filt&&d.k!==filt)continue;
    var T=d._t||(d._t=norm(d.t)),X=d._x||(d._x=norm(d.x||"")),P=d._p||(d._p=norm(d.p||"")),s=0,ok=true;
    for(var j=0;j<terms.length;j++){var wd=terms[j],st=T.indexOf(wd);
      if(st>-1){s+=st===0?60:(/[\s(\-]/.test(T.charAt(st-1))?40:20);continue}
      if(X.indexOf(wd)>-1){s+=6+Math.min(10,X.split(wd).length-1);continue}
      if(P.indexOf(wd)>-1){s+=3;continue}ok=false;break}
    if(!ok)continue;if(T===qs)s+=120;else if(T.indexOf(qs)>-1)s+=40;else if(X.indexOf(qs)>-1)s+=15;
    s+={concept:18,glossary:14,page:12,section:6,figure:2}[d.k]||0;
    out.push([s,d]);}
  out.sort(function(a,b){return b[0]-a[0]});results=out.slice(0,80).map(function(x){return x[1]});sel=0;
  if(!results.length){srBox.innerHTML='<div class="search-empty">No results for “'+esc(raw)+'”.'+(full?'':' <a href="search.html?q='+encodeURIComponent(raw)+'">Try full-text search →</a>')+'</div>';return}
  var re=new RegExp("("+terms.map(function(t){return t.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")}).join("|")+")","gi");
  srBox.innerHTML=results.map(function(d,i){var x=d.x||"",lx=norm(x),p=-1;for(var j=0;j<terms.length&&p<0;j++)p=lx.indexOf(terms[j]);
    var snip=p>60?"…"+x.slice(p-50,p+180):x.slice(0,230);
    return '<a class="sr'+(i===0?" sel":"")+'" href="'+esc(d.u)+'" data-i="'+i+'"><div class="sr-top"><span class="sr-kind k-'+d.k+'">'+d.k+'</span><span>'+esc(d.t).replace(re,"<mark>$1</mark>")+'</span></div>'+
      (d.p?'<div class="sr-path">'+esc(d.p)+'</div>':'')+(snip?'<div class="sr-snip">'+esc(snip).replace(re,"<mark>$1</mark>")+'</div>':'')+'</a>'}).join("");
  srBox.querySelectorAll(".sr").forEach(function(a){a.onclick=function(e){e.preventDefault();go(+a.getAttribute("data-i"))}});
}
function go(i){var d=results[i];if(!d)return;var parts=d.u.split("#"),qv=q.value.trim();
  var term=(qv.match(/"([^"]+)"/)||[])[1]||qv;
  var url=parts[0]+(d.k==="section"||d.k==="page"?"?hl="+encodeURIComponent(term):"")+(parts[1]?"#"+parts[1]:"");
  closeSearch();location.href=url}
q.addEventListener("input",run);
q.addEventListener("keydown",function(e){var items=srBox.querySelectorAll(".sr");if(!items.length)return;
  if(e.key==="ArrowDown"||e.key==="ArrowUp"){e.preventDefault();sel=(sel+(e.key==="ArrowDown"?1:-1)+items.length)%items.length;items.forEach(function(x,i){x.classList.toggle("sel",i===sel)});items[sel].scrollIntoView({block:"nearest"})}
  else if(e.key==="Enter"){e.preventDefault();go(sel)}});
if(full){var qq=(location.search.match(/[?&]q=([^&]*)/)||[])[1];openSearch(qq?decodeURIComponent(qq.replace(/\+/g," ")):"")}

/* ---------- home / glossary dynamic bits ---------- */
var cont=doc.getElementById("continue");
if(cont){var last=LS.get("last",null);if(last&&byFile(last.file)){cont.classList.add("show");var ca=cont.querySelector("a");ca.href=last.file+"?resume=1";ca.textContent=last.title}}
var meter=doc.getElementById("overall-progress");
if(meter){var tot=NAV.pages.filter(function(p){return p.kind==="section"||p.kind==="chapter"}).length,nr=0;for(var f in read)if(byFile(f))nr++;
  meter.querySelector("i").style.width=(nr/tot*100)+"%";var lbl=doc.getElementById("progress-label");if(lbl)lbl.textContent=nr+" of "+tot+" pages marked as read"}
doc.querySelectorAll(".ch-topics a").forEach(function(a){if(read[a.getAttribute("href")])a.classList.add("read")});
var gf=doc.getElementById("gl-filter");
if(gf)gf.addEventListener("input",function(){var v=norm(gf.value.trim());doc.querySelectorAll("dl.glossary>div").forEach(function(d){d.style.display=!v||norm(d.textContent).indexOf(v)>-1?"":"none"})});
})();
