// Copyright © 2026 Randall Coulter — GPL-3.0
(() => {
  'use strict';
  const hosts = new Set(['www.youtube.com','youtube.com','m.youtube.com','music.youtube.com','www.youtube-nocookie.com','youtube-nocookie.com']);
  if (location.protocol !== 'https:' || !hosts.has(location.hostname) || window.__aegisVideo062) return;
  Object.defineProperty(window,'__aegisVideo062',{value:true});
  function clean(player) {
    if (!player || typeof player !== 'object' || !(player.videoDetails || player.streamingData)) return false;
    let changed = false;
    const config=player.adBreakHeartbeatParams;
    if (config && typeof config==='object' && Array.isArray(config.adBreaks) && config.adBreaks.length) {
      try {config.adBreaks=[];changed=true;} catch (_) {}
    }
    for (const key of ['adPlacements','playerAds','adSlots','adBreaks']) {
      if (Array.isArray(player[key]) && player[key].length) {
        try { player[key] = []; changed = true; } catch (_) {}
      }
    }
    return changed;
  }
  function filter(obj) {
    let changed = clean(obj);
    if (obj && typeof obj === 'object') {
      if (clean(obj.response?.player)) changed=true;
      if (clean(obj.response?.playerResponse)) changed=true;
      if (clean(obj.playerResponse)) changed = true;
      if (Array.isArray(obj.playerResponses)) for (const p of obj.playerResponses) {
        if (clean(p)) changed=true;
      }
      if (Array.isArray(obj)) for (const part of obj) {
        if (clean(part?.response?.playerResponse)) changed=true;
        if (part && clean(part.playerResponse)) changed = true;
      }
    }
    return changed;
  }
  // Initial player configuration on full navigations.
  try {
    let initial=window.ytInitialPlayerResponse;
    clean(initial);
    if (!Object.getOwnPropertyDescriptor(window,'ytInitialPlayerResponse')) {
      Object.defineProperty(window,'ytInitialPlayerResponse',{
        configurable:true,enumerable:true,get(){return initial;},set(data){clean(data);initial=data;}
      });
    }
  } catch (_) {}
  // Restrict response handling to YouTube's player metadata, never media files.
  const nativeFetch=window.fetch;
  if (nativeFetch) window.fetch=async function(...args) {
    const response=await Reflect.apply(nativeFetch,this,args);
    try {
      if (!response.ok || !response.url) return response;
      const u=new URL(response.url);
      if (u.origin!==location.origin || !/^\/youtubei\/v1\/(player|next)$/.test(u.pathname)) return response;
      if (!(response.headers.get('content-type')||'').includes('json')) return response;
      const text=await response.clone().text();
      const prefix=text.startsWith(")]}'") ? text.slice(0,4) : '';
      const data=JSON.parse(text.slice(prefix.length));
      if (!filter(data)) return response;
      const headers=new Headers(response.headers);
      headers.delete('content-length');headers.delete('content-encoding');
      const out=new Response(prefix+JSON.stringify(data),{status:response.status,statusText:response.statusText,headers});
      Object.defineProperty(out,'url',{value:response.url});
      return out;
    } catch (_) {return response;}
  };
  // Only alter media inside a player explicitly marked as playing an ad.
  let active=null,timer=0;
  const clicked=new WeakMap();
  function restore(){
    if(!active)return;
    const {video,muted,rate,badge,fast}=active;
    active=null;
    clearInterval(timer);
    video.removeAttribute('data-aegis-ad');
    badge.remove();
    if(fast && video.playbackRate===16)video.playbackRate=rate;
    if(!muted && video.muted)video.muted=false;
  }
  function suppress(player,video){
    if(!active){
      const badge=document.createElement('span');
      badge.textContent='Aevora • Ad muted';
      badge.style.cssText='position:absolute;top:12px;left:12px;pointer-events:none;z-index:40;background:#101d26;color:#67e2c5;padding:7px 12px;border-radius:6px;font:14px sans-serif';
      active={video,badge,rate:video.playbackRate,muted:video.muted,fast:false};
      video.setAttribute('data-aegis-ad','');
      player.appendChild(badge);
      timer=setInterval(skip,250);
    }
    if(!video.muted)video.muted=true;
    // Avoid seeking. Only accelerate a separate short clip whose duration
    // differs from the requested video's known length.
    const details=window.ytInitialPlayerResponse?.videoDetails;
    const id=new URL(location.href).searchParams.get('v');
    if(!active.fast && id && details?.videoId===id && video.readyState>=1 &&
       video.duration>0 && video.duration<=120 && Number(details.lengthSeconds)>video.duration+5){
      try{video.playbackRate=16;active.fast=true;}catch(_){}
    }
  }
  function skip() {
    const player=document.querySelector('#movie_player.ad-showing, .html5-video-player.ad-showing, .html5-video-player.ad-interrupting');
    const video=player?.querySelector('video.html5-main-video') || player?.querySelector('video');
    if(active && (active.video!==video || !player?.contains(active.badge)))restore();
    if(!player)return;
    if(video)suppress(player,video);

    const candidates=player.querySelectorAll('button.ytp-skip-ad-button,button.ytp-ad-skip-button,button.ytp-ad-skip-button-modern,button.ytp-ad-skip-button-slot,button.ytp-ad-skip-button-mobile,button.ytp-skip-ad-button-modern,.ytp-ad-skip-button-container button,.ytp-skip-ad-button-container button,.ytp-skip-ad-button[role="button"],.ytp-ad-skip-button-modern[role="button"],ytm-skip-ad-button-renderer button,ytm-ad-skip-button-renderer button,button.ytp-skip-ad-button-mobile,.ytp-ad-skip-button-slot button,button.ytp-ad-skip-button-v2,button.ytp-skip-ad-button-v2,ytm-skip-ad-renderer button,.ytp-ad-skip-button-modern button');
    for (const b of candidates) {
      if (b.closest?.('[hidden],[inert],[aria-hidden="true"],[aria-disabled="true"]') || b.disabled || b.getAttribute('aria-disabled')==='true' || !b.getClientRects().length) continue;
      const style=getComputedStyle(b);
      if (style.visibility!=='visible' || style.pointerEvents==='none' || style.opacity==='0') continue;
      const now=Date.now();
      if(clicked.has(b) && now-clicked.get(b)<900)break;
      clicked.set(b,now);b.click();break;
    }
  }
  function start(){
    if (document.createElement && document.documentElement) {
      const style=document.createElement('style');
      style.textContent='video[data-aegis-ad]{opacity:0!important}ytm-promoted-sparkles-web-renderer,ytm-in-feed-ad-layout-renderer,ytm-display-ad-renderer,ytd-promoted-sparkles-text-search-renderer,ytm-promoted-video-renderer,ytd-ad-slot-renderer,ytm-promoted-sparkles-text-search-renderer,ytd-action-companion-ad-renderer,ytm-companion-ad-renderer,ytd-statement-banner-renderer[is-ad],ytm-promoted-sparkles-text-search-renderer,ytd-in-feed-ad-layout-renderer,ytm-ad-slot-renderer,ytd-promoted-sparkles-text-search-renderer,ytd-companion-slot-renderer,ytd-ad-slot-renderer,ytm-ad-slot-renderer,ytd-display-ad-renderer,ytd-promoted-sparkles-web-renderer,ytd-in-feed-ad-layout-renderer,ytd-promoted-video-renderer,ytm-promoted-video-renderer,ytd-banner-promo-renderer,#masthead-ad,.ytp-ad-overlay-container{display:none!important}';
      document.documentElement.appendChild(style);
    }
    document.addEventListener('playing',skip,true);
    document.addEventListener('loadedmetadata',skip,true);
    document.addEventListener('emptied',e=>{if(active?.video===e.target)restore();},true);
    window.addEventListener('pagehide',restore);
    window.addEventListener('pageshow',skip);
    document.addEventListener('yt-navigate-finish',skip);
    document.addEventListener('yt-player-updated',skip);
    skip();
    let pending=false;
    const observer=new MutationObserver(records=>{
      // Ignore unrelated class changes in comments and recommendations.
      if(!active && records.length && records.every(r=>r.type==='attributes' &&
          !r.target.closest?.('#movie_player,.html5-video-player')))return;
      if(active && !active.video.closest('.ad-showing,.ad-interrupting'))restore();
      if(pending)return;
      pending=true;
      setTimeout(()=>{pending=false;skip();},30);
    });
    observer.observe(document.documentElement,{subtree:true,childList:true,attributes:true,attributeFilter:['class','disabled','aria-disabled','hidden','inert','aria-hidden']});
  }
  if(document.documentElement)start();else document.addEventListener('DOMContentLoaded',start,{once:true});
})();
