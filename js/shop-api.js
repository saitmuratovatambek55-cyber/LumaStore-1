const demoProducts=[
{id:1,name:"CloudTone Headphones",category:"Audio",price:59,description:"Comfortable wireless sound for study and travel.",emoji:"🎧",colour:"#e8e6ff"},
{id:2,name:"KeyLite Mechanical Keyboard",category:"Desk",price:74,description:"A satisfying, compact keyboard for your setup.",emoji:"⌨️",colour:"#e4f1e7"},
{id:3,name:"PocketBeat Speaker",category:"Audio",price:39,description:"Portable sound with a rich tone.",emoji:"🔊",colour:"#fce8d9"},
{id:4,name:"FlexCharge USB-C Cable",category:"Power",price:12,description:"A durable everyday cable for compatible devices.",emoji:"🔌",colour:"#e2f0f6"},
{id:5,name:"GlowDesk Lamp",category:"Desk",price:32,description:"Soft adjustable light for focused evenings.",emoji:"💡",colour:"#fff1c9"},
{id:6,name:"SnapGrip Phone Stand",category:"Accessories",price:18,description:"A sturdy stand for calls, videos and recipes.",emoji:"📱",colour:"#f9e3ed"},
{id:7,name:"TravelPower 10K",category:"Power",price:45,description:"A compact 10,000 mAh power bank for daily trips.",emoji:"🔋",colour:"#e5eadf"},
{id:8,name:"Studio Mouse",category:"Accessories",price:27,description:"A comfortable wireless mouse for work and study.",emoji:"🖱️",colour:"#e9e5dd"}];
let products=[...demoProducts],cart=(()=>{try{return JSON.parse(localStorage.getItem("luma_cart")||"[]")}catch{return []}})(),currentUser=null; window.lumaProducts=products;
const $=s=>document.querySelector(s),money=v=>"$"+Number(v).toFixed(2);
async function api(path,options={}){
 const response=await fetch(path,{...options,headers:{"Content-Type":"application/json",...(options.headers||{})},credentials:"same-origin"});
 let data={};try{data=await response.json()}catch{}
 if(!response.ok)throw new Error(data.error||"The request could not be completed.");
 return data;
}
async function loadProducts(){try{products=await api("/api/products")}catch{products=[...demoProducts]}window.lumaProducts=products;renderProducts()}
function escapeHTML(value){return String(value).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
function renderProducts(){
 const search=($("#search")?.value||"").toLowerCase(),category=$("#category")?.value||"all";
 const filtered=products.filter(p=>(p.name+" "+p.description).toLowerCase().includes(search)&&(category==="all"||p.category===category));
 const grid=$("#product-grid");if(!grid)return;
 grid.innerHTML=filtered.length?filtered.map(p=>'<article class="product-card"><div class="product-visual" style="background:'+escapeHTML(p.colour||"#e9eee7")+'"><span class="product-category">'+escapeHTML(p.category)+'</span>'+'<div class="product-3d" data-model="'+({1:"headphones",2:"keyboard",3:"speaker",4:"cable",5:"lamp",6:"stand",7:"powerbank",8:"mouse"}[p.id]||"headphones")+'" data-bg="'+escapeHTML(p.colour||"#edf1eb")+'"><span class="model-hint">Drag to rotate · Pencil for scale</span></div>'+'</div><div class="product-info"><h3>'+escapeHTML(p.name)+'</h3><p>'+escapeHTML(p.description)+'</p><div class="product-bottom"><span class="price">'+money(p.price)+'</span><button class="add-button" data-add="'+p.id+'">Add to bag +</button></div></div></article>').join(""):"<p>No products match your search.</p>";
 grid.querySelectorAll("[data-add]").forEach(b=>b.addEventListener("click",()=>addToCart(Number(b.dataset.add))));
}
function addToCart(id){const p=products.find(x=>x.id===id);if(!p)return;const found=cart.find(x=>x.id===id);found?found.quantity++:cart.push({...p,quantity:1});updateCart();toast(p.name+" added to your bag")}
function updateCart(){
 try{localStorage.setItem("luma_cart",JSON.stringify(cart))}catch{}
 const count=$("#cart-count"),items=$("#cart-items"),total=$("#cart-total");
 if(count)count.textContent=cart.reduce((s,x)=>s+x.quantity,0);
 if(items)items.innerHTML=cart.length?cart.map(x=>'<div class="cart-row"><span>'+escapeHTML(x.name)+' × '+x.quantity+'</span><span>'+money(x.price*x.quantity)+' <button data-remove="'+x.id+'">Remove</button></span></div>').join(""):"<p>Your bag is empty.</p>";
 if(total)total.textContent="Total: "+money(cart.reduce((s,x)=>s+x.price*x.quantity,0));
 items?.querySelectorAll("[data-remove]").forEach(b=>b.addEventListener("click",()=>{cart=cart.filter(x=>x.id!==Number(b.dataset.remove));updateCart()}));
}
function toast(message){const el=$("#toast");if(!el)return;el.textContent=message;el.classList.add("show");setTimeout(()=>el.classList.remove("show"),2600)}
function showAuth(){
 const area=$("#account-area");if(!area)return;
 area.innerHTML=currentUser?'<span class="account-greeting">Hi, '+escapeHTML(currentUser.name)+'</span> <button id="logout-button" class="account-button" type="button">Sign out</button>':'<a href="login.html">Sign in</a> <a href="register.html">Create account</a>';
 $("#logout-button")?.addEventListener("click",async()=>{try{await api("/api/logout",{method:"POST",body:"{}"});currentUser=null;showAuth();toast("You have signed out.")}catch(e){toast(e.message)}});
}
async function loadCurrentUser(){try{const result=await api("/api/me");currentUser=result.user}catch{currentUser=null}showAuth()}
async function submitAuth(form,kind){
 const message=$("#auth-message"),button=form.querySelector('button[type="submit"]');
 if(message)message.textContent="";
 const values=Object.fromEntries(new FormData(form));
 if(kind==="register"&&values.password!==values.confirm_password){message.textContent="The passwords do not match.";return}
 if(button)button.disabled=true;
 try{
  const payload=kind==="register"?{name:values.name,email:values.email,password:values.password}:{email:values.email,password:values.password};
  const result=await api("/api/"+kind,{method:"POST",body:JSON.stringify(payload)});
  currentUser=result.user;showAuth();
  if(message)message.textContent="Success! Redirecting to the shop…";
  window.location.href="index.html";
 }catch(e){if(message)message.textContent=e.message}
 finally{if(button)button.disabled=false}
}
document.addEventListener("DOMContentLoaded",()=>{
 loadProducts();loadCurrentUser();
 $("#search")?.addEventListener("input",renderProducts);
 $("#category")?.addEventListener("change",renderProducts);
 $("#cart-button")?.addEventListener("click",()=>$("#cart-dialog")?.showModal());
 $("#close-cart")?.addEventListener("click",()=>$("#cart-dialog")?.close());
 $("#register-form")?.addEventListener("submit",e=>{e.preventDefault();submitAuth(e.currentTarget,"register")});
 $("#login-form")?.addEventListener("submit",e=>{e.preventDefault();submitAuth(e.currentTarget,"login")});
 $("#checkout")?.addEventListener("click",async()=>{
  if(!cart.length){toast("Your bag is empty.");return}
  if(!currentUser){toast("Please sign in before placing an order.");window.location.href="login.html";return}
  try{await api("/api/orders",{method:"POST",body:JSON.stringify({items:cart.map(x=>({product_id:x.id,quantity:x.quantity}))})});toast("Your demo order has been saved.");cart=[];updateCart();$("#cart-dialog").close()}
  catch(e){toast(e.message);if(e.message.toLowerCase().includes("sign in"))window.location.href="login.html"}
 });
 updateCart();
});
