#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""starter_singlefile.py — 通道 A（单文件直出 + 16:9 PDF）可复用骨架。

配套样式：templates/theme_editorial_navy_coral.css（暖白深蓝珊瑚红 · 律所/实务讲稿风）
内置能力：
- 1600×900 固定舞台 + 等比自适应缩放 + @page 精确 16:9 打印导出
- 自动连续页码（nextnum）+ 右上角章节面包屑（ch-tag）
- 深色点阵章节页 + 浅色小节过渡页 + 现场交互切换对比组件（p_toggle_compare）
- 左侧微缩图目录抽屉（G）+ 点击图片放大灯箱 + 深浅页无闪烁全屏底色同步 + 尾页交互粒子
"""
import base64
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
CSS_PATH = HERE / "theme_editorial_navy_coral.css"

_NO = [0]
_CH = [""]
_IMG_CACHE = {}


def img_uri(path: str, max_w: int = 1600) -> str:
    """将本地图片转为 Base64 Data URI（零外链、断网可用、体积门禁智能压缩、SHA-256 去重）。"""
    p = Path(path)
    key = (str(p.resolve()), max_w)
    if key not in _IMG_CACHE:
        raw = p.read_bytes()
        ext = p.suffix.lower().lstrip(".")
        mime = "svg+xml" if ext == "svg" else ("jpeg" if ext in ("jpg", "jpeg") else (ext or "png"))
        best_bytes, best_mime = raw, mime
        if ext not in ("svg", "gif"):
            try:
                import io
                from PIL import Image
                im = Image.open(io.BytesIO(raw))
                if im.width > max_w:
                    im = im.resize((max_w, max(1, int(im.height * max_w / im.width))), Image.LANCZOS)
                has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
                candidates = [("PNG", "png", {"optimize": True})]
                if not has_alpha:
                    candidates.append(("JPEG", "jpeg", {"quality": 84, "optimize": True}))
                for fmt, cmime, kw in candidates:
                    buf = io.BytesIO()
                    (im if fmt == "PNG" else im.convert("RGB")).save(buf, format=fmt, **kw)
                    b = buf.getvalue()
                    if len(b) < len(best_bytes):
                        best_bytes, best_mime = b, cmime
            except Exception:
                pass
        _IMG_CACHE[key] = f"data:image/{best_mime};base64," + base64.b64encode(best_bytes).decode()
    return _IMG_CACHE[key]


def set_ch(label: str) -> None:
    _CH[0] = label


def nextnum() -> int:
    _NO[0] += 1
    return _NO[0]


def foot(n: int, total: int, dark: bool = False) -> str:
    cls = "foot dark" if dark else "foot"
    return f'<div class="{cls}"><b>{n:02d}</b>&nbsp; / {total}</div>'


def sec(inner: str, extra_cls: str = "", extra_id: str = "") -> str:
    cid = f' id="{extra_id}"' if extra_id else ""
    cls = f"slide {extra_cls}".strip()
    return f'<section class="{cls}"{cid}>{inner}</section>'


def hdr(title: str, kicker: str = "") -> str:
    """去 AI 味约定：默认不加 .lead 灰色副标题，让主标题本身说清观点。"""
    k = f'<div class="kicker">{kicker}</div>' if kicker else ""
    return f'<div class="hdr">{k}<div class="title">{title}</div></div>'


def page(title: str, total: int, body: str = "", pn: str = "", banner: str = "") -> str:
    n = nextnum()
    kicker = (
        f'<div style="font-size:14px;letter-spacing:2px;color:#E85035;font-weight:800;margin-bottom:10px">{banner}</div>'
        if banner else ""
    )
    ch = f'<div class="ch-tag">{_CH[0]}</div>' if _CH[0] else ""
    return sec(f'''{ch}<div class="pad" style="display:flex;flex-direction:column">
  {hdr(title, kicker)}
  <div class="body" style="flex:1 1 auto;min-height:0;margin-top:26px;display:flex;flex-direction:column;justify-content:center">
    {body}
  </div>
  {pn}
</div>{foot(n, total)}''')


def p_cover(title_hi: str, title_sub: str, speaker: str, titles: list[str], total: int, has_wm: bool = False) -> str:
    nextnum()
    tline = "".join(f"<span>{t}</span>" for t in titles)
    wm = '<div class="wm cover"></div>' if has_wm else ""
    return sec(f'''<div class="cover-title"><span class="hi">{title_hi}</span><br>{title_sub}</div>
<div class="speaker"><strong>{speaker}</strong>{tline}</div>
{wm}
{foot(1, total)}''')


def p_section_dark(num: int, name: str, total: int) -> str:
    """深色点阵建筑感章节页（无水印干扰，编号与标题分离不重叠）。"""
    return f'''<section class="slide dark">
  <div class="sec-bg-num">{num:02d}</div>
  <div class="sec-kicker">第 {num} 部分</div>
  <div class="sec-rule"></div>
  <div class="sec-name">{name}</div>
  {foot(nextnum(), total, True)}
</section>'''


def p_section_light(kicker: str, line1: str, line2_hi: str, left_card: tuple[str, str, str], right_card: tuple[str, str, str], total: int) -> str:
    """浅色小节过渡页（用于同一大章内的逻辑转折，不打断节奏）。"""
    ch = f'<div class="ch-tag">{_CH[0]}</div>' if _CH[0] else ""
    return sec(f'''{ch}<div class="pad" style="display:flex;flex-direction:column;justify-content:center">
  <div style="font-size:15px;font-weight:800;letter-spacing:3px;color:#E85035;margin-bottom:20px">{kicker}</div>
  <div style="font-size:56px;font-weight:800;line-height:1.28;color:#14223B;letter-spacing:-1px;max-width:1120px">
    {line1}<br><span style="color:#E85035">{line2_hi}</span>
  </div>
  <div style="width:76px;height:5px;border-radius:3px;background:#E85035;margin:34px 0 36px"></div>
  <div style="display:flex;gap:28px;max-width:1100px">
    <div style="flex:1;background:#fff;border:1px solid #DDE3EA;border-radius:14px;padding:24px 28px">
      <div style="font-size:14px;font-weight:800;color:#8490A0;letter-spacing:.1em">{left_card[0]}</div>
      <div style="font-size:23px;font-weight:700;color:#14223B;margin-top:8px">{left_card[1]}</div>
      <div style="font-size:17px;color:#4A586E;margin-top:6px;line-height:1.6">{left_card[2]}</div>
    </div>
    <div style="flex:1;background:#FFFBF2;border:1.5px solid #E85035;border-radius:14px;padding:24px 28px">
      <div style="font-size:14px;font-weight:800;color:#D9442B;letter-spacing:.1em">{right_card[0]}</div>
      <div style="font-size:23px;font-weight:700;color:#14223B;margin-top:8px">{right_card[1]}</div>
      <div style="font-size:17px;color:#4A586E;margin-top:6px;line-height:1.6">{right_card[2]}</div>
    </div>
  </div>
</div>{foot(nextnum(), total)}''')


def p_toggle_compare(title: str, total: int, bad_opt: tuple[str, str, str], good_opt: tuple[str, str, str],
                     tab_labels: tuple[str, str], bad_pane_html: str, good_pane_html: str) -> str:
    """现场交互切换对比页：点击左侧卡片或右侧按钮实时切换（阻止冒泡，不误翻页）。"""
    body = f'''<div class="p10-demo" style="display:grid;grid-template-columns:0.9fr 1.1fr;gap:44px;flex:0 0 auto;align-items:stretch">
  <div style="display:flex;flex-direction:column;gap:18px;justify-content:center">
    <div style="font-size:14px;font-weight:700;color:#8490A0;letter-spacing:.08em">点击左侧条件或右侧按钮，现场切换产出对比：</div>
    <button type="button" class="p10-opt" data-mode="bad" style="text-align:left;cursor:pointer;background:#F4F2ED;border:1.5px solid #C7D0DC;border-left:5px solid #8490A0;border-radius:12px;padding:22px 24px;transition:all .18s">
      <div style="display:flex;justify-content:space-between;align-items:center">
        <span style="font-size:13px;font-weight:800;color:#657184;letter-spacing:.1em">{bad_opt[0]}</span>
        <span class="p10-badge" style="font-size:12px;padding:3px 10px;border-radius:999px;background:#E2E6EC;color:#4A586E;font-weight:700">点击看产出</span>
      </div>
      <div style="font-size:20px;font-weight:700;color:#4A586E;margin-top:10px;line-height:1.5">{bad_opt[1]}</div>
      <div style="font-size:16px;line-height:1.6;color:#8490A0;margin-top:8px">{bad_opt[2]}</div>
    </button>
    <button type="button" class="p10-opt active" data-mode="good" style="text-align:left;cursor:pointer;background:#FFFBF2;border:2px solid #E85035;border-left:5px solid #E85035;border-radius:12px;padding:22px 24px;box-shadow:0 12px 28px rgba(232,80,53,.10);transition:all .18s">
      <div style="display:flex;justify-content:space-between;align-items:center">
        <span style="font-size:13px;font-weight:800;color:#D9442B;letter-spacing:.1em">{good_opt[0]}</span>
        <span class="p10-badge" style="font-size:12px;padding:3px 10px;border-radius:999px;background:#E85035;color:#fff;font-weight:700">当前展示</span>
      </div>
      <div style="font-size:20px;font-weight:700;color:#14223B;margin-top:10px;line-height:1.5">{good_opt[1]}</div>
      <div style="font-size:16px;line-height:1.6;color:#4A586E;margin-top:8px">{good_opt[2]}</div>
    </button>
  </div>
  <div class="panel" style="padding:22px 26px;display:flex;flex-direction:column">
    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:16px;padding-bottom:12px;border-bottom:1px solid #EEF1F5">
      <span style="font-size:15px;font-weight:700;color:#14223B">产出结果预览</span>
      <div style="display:flex;gap:8px;background:#F3F1EC;padding:4px;border-radius:10px">
        <button type="button" class="p10-tab" data-mode="bad" style="cursor:pointer;border:none;padding:7px 14px;border-radius:7px;font-size:14px;font-weight:700;background:transparent;color:#657184">{tab_labels[0]}</button>
        <button type="button" class="p10-tab active" data-mode="good" style="cursor:pointer;border:none;padding:7px 14px;border-radius:7px;font-size:14px;font-weight:700;background:#14223B;color:#fff">{tab_labels[1]}</button>
      </div>
    </div>
    <div class="p10-pane" data-pane="bad" style="display:none;flex:1;flex-direction:column;justify-content:space-between">{bad_pane_html}</div>
    <div class="p10-pane" data-pane="good" style="display:flex;flex:1;flex-direction:column;justify-content:space-between">{good_pane_html}</div>
  </div>
</div>'''
    return page(title, total, body=body)


def p_image_grid(title: str, total: int, images: list[tuple[str, str]], layout: str = "auto", pn: str = "") -> str:
    """IMG-1 ~ IMG-6 自适应图片网格页（支持 E 键浏览器原地拖图替换/加图/删图/切版式）。
    images: [(本地图片路径或DataURI, 图注), ...]
    """
    n = len(images)
    if layout == "auto":
        layout = "IMG-1" if n <= 1 else ("IMG-2" if n == 2 else ("IMG-3" if n == 3 else ("IMG-4" if n == 4 else "IMG-6")))
    slots = ""
    for src, cap in images:
        uri = src if src.startswith("data:") else img_uri(src)
        cap_html = f'<div class="cap" contenteditable="false">{cap}</div>' if cap else ""
        slots += (
            f'<div class="img-slot">'
            f'<button type="button" class="img-del" title="删除此图">×</button>'
            f'<img src="{uri}" alt="{cap}">{cap_html}</div>'
        )
    toolbar = '''<div class="img-bar no-print">
  <span><b>图片编辑：</b>拖入图片框可原地替换</span>
  <button type="button" class="img-add primary">＋ 加图</button>
  <select class="img-layout-sel" title="切换图片版式">
    <option value="auto">自动适配</option><option value="IMG-1">IMG-1 单图</option>
    <option value="IMG-2">IMG-2 双图</option><option value="IMG-3">IMG-3 一主两副</option>
    <option value="IMG-4">IMG-4 四宫格</option><option value="IMG-6">IMG-6 六图墙</option>
  </select>
</div>'''
    body = f'{toolbar}<div class="img-grid" data-layout="{layout}">{slots}</div>'
    return page(title, total, body=body, pn=pn)


def p_thanks(tagline: str, speaker: str, total: int) -> str:
    """深色星云交互粒子尾页。"""
    return f'''<section class="slide dark" id="slide-thanks">
  <canvas id="thanks-particles" width="1600" height="900"></canvas>
  <div class="pad" style="position:relative;z-index:2;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center">
    <div style="font-size:16px;letter-spacing:.35em;color:#FFB15E;font-weight:700">T H A N K S</div>
    <div style="font-size:52px;font-weight:800;color:#fff;margin-top:22px;line-height:1.35">{tagline}</div>
    <div style="font-size:20px;color:#AEBACB;margin-top:26px">{speaker}</div>
  </div>
  {foot(nextnum(), total, True)}
</section>'''


DECK_JS = r'''
const slides=[...document.querySelectorAll('.slide')], N=slides.length;
const bar=document.getElementById('bar'), hud=document.getElementById('hud');
const deck=document.getElementById('deck');
const thumbBtn=document.getElementById('thumb-btn');
const thumbDrawer=document.getElementById('thumb-drawer');
const thumbList=document.getElementById('thumb-list');
let i=0;
function getTitle(s, idx){
  const el=s.querySelector('.title,.sec-name,.cover-title');
  return el ? el.textContent.replace(/\s+/g,' ').trim().slice(0,28) : ('第 '+(idx+1)+' 页');
}
function buildThumbs(){
  if(!thumbList||thumbList.children.length) return;
  let lastCh=null;
  slides.forEach((s,idx)=>{
    const chEl=s.querySelector('.ch-tag');
    const chTxt=chEl ? chEl.textContent.trim() : '';
    if(chTxt && chTxt!==lastCh){
      lastCh=chTxt;
      const g=document.createElement('div');
      g.className='thumb-group';
      g.style.cssText='font-size:11px;font-weight:800;color:#8490A0;letter-spacing:.08em;padding:10px 4px 4px;margin-top:4px;border-top:1px solid #EEF1F5';
      g.textContent=chTxt;
      thumbList.appendChild(g);
    }
    const item=document.createElement('button');
    item.type='button'; item.className='thumb-item'; item.dataset.idx=idx;
    const isDark=s.classList.contains('dark');
    const ttl=getTitle(s,idx);
    item.dataset.search=(String(idx+1)+' '+ttl+' '+chTxt).toLowerCase();
    item.innerHTML=`<div class="thumb-preview ${isDark?'dark':''}"><span class="tp-num">${String(idx+1).padStart(2,'0')}</span><span class="tp-title">${ttl}</span></div>`;
    item.addEventListener('click',e=>{e.stopPropagation(); go(idx); toggleThumbs(false);});
    thumbList.appendChild(item);
  });
  const sf=document.getElementById('thumb-filter');
  if(sf){
    sf.addEventListener('click',e=>e.stopPropagation());
    sf.addEventListener('keydown',e=>{
      e.stopPropagation();
      if(e.key==='Escape'){sf.value=''; sf.dispatchEvent(new Event('input')); toggleThumbs(false);}
      if(e.key==='Enter'){
        const first=thumbList.querySelector('.thumb-item:not([style*="display: none"])');
        if(first){go(parseInt(first.dataset.idx,10)); toggleThumbs(false);}
      }
    });
    sf.addEventListener('input',()=>{
      const q=sf.value.trim().toLowerCase();
      thumbList.querySelectorAll('.thumb-item').forEach(el=>{
        el.style.display=(!q || el.dataset.search.includes(q)) ? '' : 'none';
      });
      thumbList.querySelectorAll('.thumb-group').forEach(g=>{g.style.display=q ? 'none' : '';});
    });
  }
}
function toggleThumbs(force){
  if(!thumbDrawer) return;
  const open=force!==undefined ? force : !thumbDrawer.classList.contains('open');
  if(open) buildThumbs();
  thumbDrawer.classList.toggle('open', open);
  if(open){
    const cur=thumbList.querySelector('.thumb-item.active');
    if(cur) cur.scrollIntoView({block:'nearest'});
  }
}
if(thumbBtn) thumbBtn.addEventListener('click',e=>{e.stopPropagation(); toggleThumbs();});
function go(k){
  i=Math.max(0,Math.min(N-1,k));
  slides.forEach((s,idx)=>s.classList.toggle('on',idx===i));
  document.body.classList.toggle('is-dark', slides[i].classList.contains('dark'));
  if(bar) bar.style.width=((i+1)/N*100)+'%';
  if(hud) hud.textContent=String(i+1).padStart(2,'0')+' / '+N;
  if(thumbList){
    thumbList.querySelectorAll('.thumb-item').forEach(el=>el.classList.toggle('active', Number(el.dataset.idx)===i));
  }
  if(window.__syncParticles) window.__syncParticles();
  history.replaceState(null,'','#'+(i+1));
}
function fit(){
  const s=Math.min(innerWidth/1600, innerHeight/900);
  deck.style.transform='scale('+s+')';
}
addEventListener('resize', fit);
addEventListener('keydown', e=>{
  if(e.key==='Escape'){
    if(lb&&lb.classList.contains('open')){lb.classList.remove('open');return;}
    if(thumbDrawer&&thumbDrawer.classList.contains('open')){toggleThumbs(false);return;}
  }
  if(e.key==='g'||e.key==='G'){e.preventDefault(); toggleThumbs(); return;}
  if(e.key==='e'||e.key==='E'){e.preventDefault(); document.body.classList.toggle('img-edit'); return;}
  if(['ArrowRight','PageDown',' ','Enter'].includes(e.key)){e.preventDefault(); go(i+1);}
  else if(['ArrowLeft','PageUp','Backspace'].includes(e.key)){e.preventDefault(); go(i-1);}
  else if(e.key==='Home'){go(0);}
  else if(e.key==='End'){go(N-1);}
  else if(e.key==='f'||e.key==='F'){
    document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
  }
  else if(e.key==='p'||e.key==='P'){window.print();}
});
const lb=document.getElementById('lightbox'), lbImg=lb?lb.querySelector('img'):null;
if(lb) lb.addEventListener('click',()=>lb.classList.remove('open'));
deck.addEventListener('click',e=>{
  if(e.target.closest('.p10-opt,.p10-tab,.img-bar,.img-del')){return;}
  if(document.body.classList.contains('img-edit') && e.target.closest('.img-slot')){return;}
  const imgEl=e.target.closest('img');
  if(imgEl && !imgEl.closest('#slide-thanks') && lb && lbImg){
    e.stopPropagation(); lbImg.src=imgEl.src; lb.classList.add('open'); return;
  }
  if(thumbDrawer&&thumbDrawer.classList.contains('open')){toggleThumbs(false);return;}
  const r=deck.getBoundingClientRect();
  go(((e.clientX-r.left)/r.width)>0.5 ? i+1 : i-1);
});
const h=parseInt((location.hash||'').slice(1));
go(h ? h-1 : 0);
fit();
setTimeout(()=>{const el=document.getElementById('hint'); if(el) el.style.opacity=0;},4000);
(function(){
  document.querySelectorAll('.p10-demo').forEach(demo=>{
    function setMode(m){
      demo.querySelectorAll('.p10-pane').forEach(p=>{p.style.display=p.dataset.pane===m?'flex':'none';});
      demo.querySelectorAll('.p10-tab').forEach(b=>{
        const on=b.dataset.mode===m;
        b.style.background=on?(m==='good'?'#14223B':'#657184'):'transparent';
        b.style.color=on?'#fff':'#657184';
      });
      demo.querySelectorAll('.p10-opt').forEach(b=>{
        const on=b.dataset.mode===m, isGood=b.dataset.mode==='good';
        b.style.border=on?(isGood?'2px solid #E85035':'2px solid #657184'):'1.5px solid #DDE3EA';
        b.style.borderLeft=isGood?'5px solid #E85035':'5px solid #8490A0';
        b.style.boxShadow=on?(isGood?'0 12px 28px rgba(232,80,53,.12)':'0 10px 24px rgba(20,34,59,.08)'):'none';
        const badge=b.querySelector('.p10-badge');
        if(badge){
          badge.textContent=on?'当前展示':'点击看产出';
          badge.style.background=on?(isGood?'#E85035':'#657184'):'#E2E6EC';
          badge.style.color=on?'#fff':'#4A586E';
        }
      });
    }
    demo.querySelectorAll('.p10-opt,.p10-tab').forEach(btn=>{
      btn.addEventListener('click',e=>{e.stopPropagation(); setMode(btn.dataset.mode);});
    });
  });
})();
(function(){
  const cv=document.getElementById('thanks-particles'), sl=document.getElementById('slide-thanks');
  if(!cv||!sl) return;
  const ctx=cv.getContext('2d'), W=1600, H=900, N=115;
  const palette=['rgba(240,90,62,0.75)','rgba(255,177,94,0.72)','rgba(174,186,203,0.55)','rgba(255,255,255,0.65)'];
  const pts=Array.from({length:N},(_,k)=>{const bx=Math.random()*W,by=Math.random()*H;return{x:bx,y:by,bx,by,vx:(Math.random()-0.5)*0.45,vy:(Math.random()-0.5)*0.45,r:1.6+Math.random()*2.6,c:palette[k%palette.length],ph:Math.random()*Math.PI*2};});
  const mouse={x:-9999,y:-9999,active:false};
  sl.addEventListener('mousemove',e=>{const rc=cv.getBoundingClientRect();if(!rc.width||!rc.height)return;mouse.x=(e.clientX-rc.left)*(W/rc.width);mouse.y=(e.clientY-rc.top)*(H/rc.height);mouse.active=true;});
  sl.addEventListener('mouseleave',()=>{mouse.active=false;mouse.x=-9999;mouse.y=-9999;});
  function drawFrame(t){
    ctx.clearRect(0,0,W,H);
    for(const p of pts){
      p.bx=(p.bx+p.vx+W)%W; p.by=(p.by+p.vy+H)%H;
      let tx=p.bx+Math.sin(t*0.0012+p.ph)*10, ty=p.by+Math.cos(t*0.001+p.ph)*10;
      if(mouse.active){const dx=p.x-mouse.x,dy=p.y-mouse.y,d=Math.hypot(dx,dy);if(d<210&&d>0.1){const f=1-d/210,w=f*f*95+Math.sin(d*0.06-t*0.012)*16*f;tx=p.x+(dx/d)*w;ty=p.y+(dy/d)*w;}}
      p.x+=(tx-p.x)*0.11; p.y+=(ty-p.y)*0.11;
    }
    ctx.lineWidth=1;
    ctx.strokeStyle='rgba(255,190,140,0.13)';
    ctx.beginPath();
    for(let a=0;a<N;a++)for(let b=a+1;b<N;b++){const dx=pts[a].x-pts[b].x,dy=pts[a].y-pts[b].y;if(dx*dx+dy*dy<14500){ctx.moveTo(pts[a].x,pts[a].y);ctx.lineTo(pts[b].x,pts[b].y);}}
    ctx.stroke();
    for(const p of pts){ctx.fillStyle=p.c;ctx.beginPath();ctx.arc(p.x,p.y,p.r,0,Math.PI*2);ctx.fill();}
  }
  drawFrame(0);
  let rafId=0;
  function loop(t){if(!sl.classList.contains('on')){rafId=0;return;}drawFrame(t);rafId=requestAnimationFrame(loop);}
  window.__syncParticles=function(){if(sl.classList.contains('on')){if(!rafId)rafId=requestAnimationFrame(loop);}else if(rafId){cancelAnimationFrame(rafId);rafId=0;}};
  window.__syncParticles();
})();
(function(){
  function compressFile(file, cb){
    const reader=new FileReader();
    reader.onload=ev=>{
      const im=new Image();
      im.onload=()=>{
        const maxW=1600, scale=Math.min(1, maxW/im.width);
        const c=document.createElement('canvas');
        c.width=Math.round(im.width*scale); c.height=Math.round(im.height*scale);
        c.getContext('2d').drawImage(im,0,0,c.width,c.height);
        cb(c.toDataURL(file.type==='image/png'?'image/png':'image/jpeg', 0.86));
      };
      im.src=ev.target.result;
    };
    reader.readAsDataURL(file);
  }
  function autoLayout(grid){
    const n=grid.querySelectorAll('.img-slot').length;
    grid.dataset.layout=n<=1?'IMG-1':(n===2?'IMG-2':(n===3?'IMG-3':(n===4?'IMG-4':'IMG-6')));
  }
  function bindSlot(slot){
    slot.addEventListener('dragover',e=>{if(!document.body.classList.contains('img-edit'))return; e.preventDefault(); slot.classList.add('dragover');});
    slot.addEventListener('dragleave',()=>slot.classList.remove('dragover'));
    slot.addEventListener('drop',e=>{
      if(!document.body.classList.contains('img-edit'))return;
      e.preventDefault(); e.stopPropagation(); slot.classList.remove('dragover');
      const f=e.dataTransfer.files[0]; if(!f||!f.type.startsWith('image/'))return;
      compressFile(f, uri=>{const im=slot.querySelector('img'); if(im) im.src=uri;});
    });
    const del=slot.querySelector('.img-del');
    if(del) del.addEventListener('click',e=>{
      e.stopPropagation();
      const grid=slot.closest('.img-grid');
      slot.remove();
      if(grid) autoLayout(grid);
    });
  }
  document.querySelectorAll('.img-slot').forEach(bindSlot);
  document.querySelectorAll('.img-bar').forEach(bar=>{
    const grid=bar.nextElementSibling;
    const addBtn=bar.querySelector('.img-add'), sel=bar.querySelector('.img-layout-sel');
    if(sel && grid) sel.addEventListener('change',e=>{
      e.stopPropagation();
      if(sel.value==='auto') autoLayout(grid); else grid.dataset.layout=sel.value;
    });
    if(addBtn && grid) addBtn.addEventListener('click',e=>{
      e.stopPropagation();
      const inp=document.createElement('input'); inp.type='file'; inp.accept='image/*'; inp.multiple=true;
      inp.onchange=()=>{
        [...inp.files].forEach(f=>compressFile(f, uri=>{
          const s=document.createElement('div'); s.className='img-slot';
          s.innerHTML='<button type="button" class="img-del" title="删除此图">×</button><img src="'+uri+'" alt=""><div class="cap">'+f.name.replace(/\.[^.]+$/,'')+'</div>';
          grid.appendChild(s); bindSlot(s); autoLayout(grid);
        }));
      };
      inp.click();
    });
  });
  const expBtn=document.getElementById('img-export-btn'), exitBtn=document.getElementById('img-exit-btn');
  if(exitBtn) exitBtn.addEventListener('click',e=>{e.stopPropagation(); document.body.classList.remove('img-edit');});
  if(expBtn) expBtn.addEventListener('click',e=>{
    e.stopPropagation();
    document.body.classList.remove('img-edit');
    const html='<!doctype html>\n'+document.documentElement.outerHTML;
    const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([html],{type:'text/html;charset=utf-8'}));
    a.download=(document.title||'slides')+'-edited.html';
    a.click();
  });
})();
'''


def render_deck(title: str, slides_html: list[str], out_html: str, logo_path: str = "", logo_w_path: str = "") -> None:
    css = CSS_PATH.read_text(encoding="utf-8")
    css = css.replace("__LOGO__", img_uri(logo_path) if logo_path else "")
    css = css.replace("__LOGO_W__", img_uri(logo_w_path) if logo_w_path else "")
    total = len(slides_html)
    html = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>{css}</style>
</head>
<body>
<div id="img-edit-banner" class="no-print">
  <span>图片编辑模式（拖入图片框替换 · 点 ＋ 加图 · 点 × 删除）</span>
  <button id="img-export-btn" type="button" style="background:#E85035;color:#fff">导出新版 HTML</button>
  <button id="img-exit-btn" type="button" style="background:rgba(255,255,255,.16);color:#fff">退出 (E)</button>
</div>
<button id="thumb-btn" type="button" title="展开/收起微缩图导航 (G)">☰ 页面目录</button>
<aside id="thumb-drawer" aria-label="页面微缩图导航">
  <div id="thumb-head"><span>全部页面（{total} 页）</span><span>按 G / Esc 收起</span></div>
  <div style="padding:10px 14px 4px"><input id="thumb-filter" type="text" placeholder="搜页码或关键词，回车直达…" style="width:100%;padding:7px 10px;border:1px solid #DDE3EA;border-radius:8px;font-size:13px;outline:none"></div>
  <div id="thumb-list"></div>
</aside>
<div id="deck">
{''.join(slides_html)}
</div>
<div id="lightbox" title="点击或按 Esc 关闭"><img src="" alt=""></div>
<div id="bar"></div>
<div id="hud">01 / {total}</div>
<div id="hint">← → 翻页 · G 微缩图 · F 全屏 · P 打印 / 存 PDF</div>
<script>{DECK_JS}</script>
</body>
</html>'''
    Path(out_html).write_text(html, encoding="utf-8")
    print(f"saved {out_html} ({total} slides, {len(html)/1024/1024:.2f} MB)")


if __name__ == "__main__":
    # 最小示例：运行可生成 4 页演示样稿
    total = 4
    slides = [
        p_cover("主标题高亮词", "副标题或课程名称", "主讲人：姓名", ["头衔一", "头衔二"], total),
        p_section_dark(1, "第一部分主题", total),
        page("示例内容页标题", total, body='<div class="panel">这里放正文卡片或图表</div>'),
        p_thanks("一句收尾的话", "主讲人", total),
    ]
    render_deck("示例讲稿", slides, str(HERE / "_demo_singlefile.html"))
