/* LumaStore enhancements: persistent bag, wishlist, compare, recently viewed, reviews and theme. */
(()=> {
const $=s=>document.querySelector(s), money=n=>"$"+Number(n||0).toFixed(2);
const get=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}};
const put=(k,v)=>localStorage.setItem(k,JSON.stringify(v));
let compare=get("luma_compare",[]),recent=get("luma_recent",[]);
async function request(url,opts={}){const r=await fetch(url,{...opts,credentials:"same-origin",headers:{"Content-Type":"application/json",...(opts.headers||{})}});let d={};try{d=await r.json()}catch{}if(!r.ok)throw Error(d.error||"Request failed");return d}
function toast(s){let e=$("#toast");if(e){e.textContent=s;e.classList.add("show");setTimeout(()=>e.classList.remove("show"),2500)}}
function addEnhancements(){
 document.querySelectorAll(".product-card").forEach(card=>{
  if(card.dataset.enhanced)return;card.dataset.enhanced="1";
  const title=card.querySelector("h3")?.textContent||"";
  const product=window.lumaProducts?.find(p=>p.name===title);
  const id=product?.id||Number(card.querySelector("[data-add]")?.dataset.add);
  if(!id)return;
  const actions=document.createElement("div");actions.className="extra-actions";
  actions.innerHTML='<button type="button" data-wish="'+id+'" aria-label="Add to wishlist">♡ Wishlist</button><button type="button" data-compare="'+id+'">⇄ Compare</button><button type="button" data-details="'+id+'">Details & reviews</button>';
  card.querySelector(".product-info")?.append(actions);
  card.addEventListener("click",e=>{if(e.target.closest("button"))return;recent=[id,...recent.filter(x=>x!==id)].slice(0,8);put("luma_recent",recent)});
 });
}
const observer=new MutationObserver(addEnhancements);
document.addEventListener("DOMContentLoaded",()=>{
 const grid=$("#product-grid");if(grid){observer.observe(grid,{childList:true,subtree:true});addEnhancements()}
 const theme=get("luma_theme","light");document.documentElement.dataset.theme=theme;
 const header=document.querySelector(".site-header");
 if(header){const b=document.createElement("button");b.className="theme-toggle";b.textContent=theme==="dark"?"☀":"◐";b.title="Toggle dark mode";b.onclick=()=>{const next=document.documentElement.dataset.theme==="dark"?"light":"dark";document.documentElement.dataset.theme=next;put("luma_theme",next);b.textContent=next==="dark"?"☀":"◐"};header.append(b)}
 if($("#account-area"))request("/api/me").then(x=>{if(x.user){const a=$("#account-area");if(!a.querySelector('a[href="account.html"]')){const link=document.createElement("a");link.href="account.html";link.textContent="My account";a.prepend(link)}if(x.user.role==="admin"&&!a.querySelector('a[href="admin.html"]')){const link=document.createElement("a");link.href="admin.html";link.textContent="Admin";a.prepend(link)}}}).catch(()=>{});
 if($("#product-grid")){const h=document.createElement("div");h.className="extras-strip";h.innerHTML='<section><strong>Recently viewed</strong><span id="recent-list">Browse products to build your list.</span></section><section><strong>Compare list</strong><span id="compare-list">Choose up to 3 products.</span><button id="clear-compare" type="button">Clear</button></section>';$("#product-grid").after(h);renderLists()}
});
document.addEventListener("click",async e=>{
 const wish=e.target.closest("[data-wish]");if(wish){try{await request("/api/wishlist",{method:"POST",body:JSON.stringify({product_id:Number(wish.dataset.wish)})});toast("Saved to your account wishlist.")}catch(err){toast(err.message);if(err.message.includes("sign in"))location.href="login.html"}}
 const cmp=e.target.closest("[data-compare]");if(cmp){const id=Number(cmp.dataset.compare);if(compare.includes(id))compare=compare.filter(x=>x!==id);else if(compare.length<3)compare.push(id);else return toast("Compare up to three products.");put("luma_compare",compare);renderLists();toast("Compare list updated.")}
 if(e.target.closest("#clear-compare")){compare=[];put("luma_compare",compare);renderLists()}
 const detail=e.target.closest("[data-details]");if(detail)showDetails(Number(detail.dataset.details));
});
function renderLists(){
 const products=getProducts();const r=$("#recent-list"),c=$("#compare-list");
 if(r)r.textContent=recent.map(id=>products.find(p=>p.id===id)?.name).filter(Boolean).join(" · ")||"Browse products to build your list.";
 if(c)c.textContent=compare.map(id=>products.find(p=>p.id===id)?.name).filter(Boolean).join(" · ")||"Choose up to 3 products.";
}
function getProducts(){return window.lumaProducts||[]}
async function showDetails(id){
 const p=getProducts().find(x=>x.id===id);if(!p)return;
 let d=document.getElementById("product-detail-dialog");if(!d){d=document.createElement("dialog");d.id="product-detail-dialog";d.innerHTML='<div class="dialog-head"><h2 id="detail-title"></h2><button class="icon-button" id="detail-close" aria-label="Close">×</button></div><div id="detail-body"></div>';document.body.append(d);d.querySelector("#detail-close").onclick=()=>d.close()}
 d.querySelector("#detail-title").textContent=p.name;
 d.querySelector("#detail-body").innerHTML='<p>'+String(p.description||"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]))+'</p><p><b>'+money(p.price)+'</b> · '+Number(p.stock??0)+' in stock</p><h3>Customer reviews</h3><div id="review-list">Loading…</div><form id="review-form"><label>Rating <select name="rating" required><option value="5">5 stars</option><option value="4">4 stars</option><option value="3">3 stars</option><option value="2">2 stars</option><option value="1">1 star</option></select></label><textarea name="comment" maxlength="1000" placeholder="Write your review (only verified buyers can review)" required></textarea><button class="primary-button">Submit review</button></form>';
 try{const reviews=await request("/api/reviews/"+id);d.querySelector("#review-list").innerHTML=reviews.length?reviews.map(x=>'<p><b>'+x.rating+'/5 · '+String(x.name).replace(/[&<>]/g,"")+'</b><br>'+String(x.comment).replace(/[&<>]/g,"")+'</p>').join(""):"No reviews yet."}catch{d.querySelector("#review-list").textContent="Reviews are unavailable."}
 d.querySelector("#review-form").onsubmit=async ev=>{ev.preventDefault();const f=new FormData(ev.currentTarget);try{await request("/api/reviews",{method:"POST",body:JSON.stringify({product_id:id,rating:Number(f.get("rating")),comment:f.get("comment")})});toast("Review saved.");showDetails(id)}catch(err){toast(err.message)}};
 d.showModal();
}
})();
