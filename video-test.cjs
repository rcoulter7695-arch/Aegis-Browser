const assert=require('node:assert/strict');
const fs=require('node:fs');
global.window=global;
global.document={addEventListener(){}};
global.location=new URL('https://www.youtube.com/watch?v=fixture');
let current;
global.fetch=async()=>current;
eval(fs.readFileSync('assets/youtube.js','utf8'));
function sample(path,data) {
 current=new Response(data,{headers:{'content-type':'application/json'}});
 Object.defineProperty(current,'url',{value:new URL(path,location).href});
}
(async()=>{
 const player={videoDetails:{title:'Real content'},streamingData:{id:'preserve'},adPlacements:[1],playerAds:[1],adSlots:[1]};
 sample('/youtubei/v1/player?prettyPrint=false',JSON.stringify(player));
 const actual=await (await fetch()).json();
 assert.deepEqual(actual,{...player,adPlacements:[],playerAds:[],adSlots:[]});
 sample('/youtubei/v1/next',JSON.stringify({playerResponse:player}));
 assert.deepEqual((await (await fetch()).json()).playerResponse,actual);
 sample('/youtubei/v1/next',JSON.stringify([{response:{playerResponse:player}}]));
 assert.deepEqual((await (await fetch()).json())[0].response.playerResponse,actual);
 sample('/youtubei/v1/next',JSON.stringify({response:{player:{...player,adBreaks:[{}]}}}));
 assert.deepEqual((await (await fetch()).json()).response.player.adBreaks,[]);
 const account={loggedOut:false,visitorData:'session-test'};
 sample('/youtubei/v1/next',JSON.stringify({responseContext:account,playerResponses:[player]}));
 const next=await (await fetch()).json();
 assert.deepEqual(next.responseContext,account);
 assert.deepEqual(next.playerResponses,[actual]);
 for (const [url,data] of [['/youtubei/v1/player','broken JSON'],['/youtubei/v1/player','{"noAds":true}'],['/videoplayback',JSON.stringify(player)],['https://other.example/youtubei/v1/player',JSON.stringify(player)]]){
   sample(url,data);assert.equal(await fetch(),current);
 }
 console.log('Filtered player and next responses. Unrelated, invalid and non-ad responses unchanged.');
})();
