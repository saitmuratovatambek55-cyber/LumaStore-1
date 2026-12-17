async function api(url,options={}){const r=await fetch(url,{...options,credentials:"same-origin",cache:"no-store",headers:{"Content-Type":"application/json",...(options.headers||{})}});let d={};try{d=await r.json()}catch{}if(!r.ok)throw Error(d.error||"Request failed");return d}
const escapeHTML=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
let refreshBusy=false,lastOrderIds=new Set(),isFirstLoad=true;
function renderOrders(orders){
 const host=document.querySelector("#orders-table");
 const current=orders.map(o=>'<article class="order-line"><div><b>Order #'+o.id+'</b> · '+escapeHTML(o.name)+' · $'+Number(o.total).toFixed(2)+'<small>'+escapeHTML(o.email)+' · '+escapeHTML(o.ordered_at)+'</small></div><label class="order-status-label">Status <select data-order="'+o.id+'">'+["placed","processing","shipped","delivered","cancelled"].map(s=>'<option value="'+s+'" '+(o.status===s?"selected":"")+'>'+s[0].toUpperCase()+s.slice(1)+'</option>').join("")+'</select></label></article>').join("");
 host.innerHTML=current||"No orders yet.";
 const now=new Date().toLocaleTimeString();
 document.querySelector("#admin-refresh-time").textContent="Updated "+now+" · checks every 5 seconds";
}
async function refreshDashboard(){
 if(refreshBusy||document.hidden)return;refreshBusy=true;
 try{
  const d=await api("/api/admin/summary");
  document.querySelector("#stats").innerHTML=Object.entries(d.summary).map(([k,v])=>'<article class="stat-card"><span>'+escapeHTML(k)+'</span><strong>'+(k==="revenue"?"$"+Number(v).toFixed(2):Number(v).toLocaleString())+'</strong></article>').join("");
  const ids=new Set(d.orders.map(o=>o.id));
  if(!isFirstLoad&&[...ids].some(id=>!lastOrderIds.has(id)))document.querySelector("#admin-live-notice").textContent="A new order has arrived.";
  lastOrderIds=ids;isFirstLoad=false;renderOrders(d.orders);return true;
 }catch(e){document.querySelector("#admin-message").textContent=e.message;if(e.message.toLowerCase().includes("administrator")||e.message.toLowerCase().includes("sign in"))clearInterval(window.lumaAdminRefresh);return false}
 finally{refreshBusy=false}
}
document.addEventListener("DOMContentLoaded",async()=>{
 const msg=document.querySelector("#admin-message");
 const form=document.querySelector("#product-form");
 const orders=document.querySelector("#orders-table");
 const live=document.createElement("p");live.id="admin-live-notice";live.className="muted";orders.before(live);
 const stamp=document.createElement("p");stamp.id="admin-refresh-time";stamp.className="muted";orders.before(stamp);
 const accessOk=await refreshDashboard();if(!accessOk){form.hidden=true;return}msg.textContent="Administrator access confirmed. New orders are checked automatically."
 form.onsubmit=async e=>{e.preventDefault();const x=Object.fromEntries(new FormData(e.currentTarget));x.price=Number(x.price);x.stock=Number(x.stock);x.category_id=Number(x.category_id);try{await api("/api/admin/product",{method:"POST",body:JSON.stringify(x)});alert("Product added.");e.currentTarget.reset();await refreshDashboard()}catch(err){alert(err.message)}};
 orders.addEventListener("change",async e=>{if(!e.target.dataset.order)return;try{await api("/api/admin/order-status",{method:"POST",body:JSON.stringify({order_id:Number(e.target.dataset.order),status:e.target.value})});await refreshDashboard()}catch(err){alert(err.message);await refreshDashboard()}});
 window.lumaAdminRefresh=setInterval(refreshDashboard,5000);
 document.addEventListener("visibilitychange",()=>{if(!document.hidden)refreshDashboard()});
});
