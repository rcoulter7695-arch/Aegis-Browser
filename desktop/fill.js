(site,user,secret,mode='fill')=>{
  if(window.top!==window || location.origin!==site || document.visibilityState!=='visible')return false;
  const visible=e=>{
    const style=getComputedStyle(e);
    return !e.disabled&&!e.readOnly&&e.getClientRects().length>0&&style.visibility==='visible'&&style.opacity!=='0'&&e.offsetWidth>2&&e.offsetHeight>2;
  };
  const fields=Array.from(document.querySelectorAll('input[type=password]')).filter(visible);
  if(fields.length!==1||/new-password|one-time-code/.test(fields[0].autocomplete))return false;
  const pass=fields[0],form=pass.form;
  function same(){
    if(location.origin!==site||!pass.isConnected||pass.form!==form||!visible(pass))return false;
    if(!form)return true;
    try{
      const action=form.getAttribute('action');
      return !action||new URL(action,document.baseURI).origin===site;
    }catch(_){return false;}
  }
  if(!same())return false;
  if(mode==='probe')return true;
  const names=Array.from((form||document).querySelectorAll('input')).filter(e=>visible(e)&&['email','text','tel'].includes(e.type)&&!e.autocomplete.includes('one-time-code'));
  const name=names.find(e=>e.autocomplete.split(/\s+/).includes('username')||e.type==='email')||(names.length===1?names[0]:null);
  // Only the native Save login action requests these fields, after vault unlock.
  if(mode==='save')return name&&name.value.trim()&&pass.value?[name.value.trim(),pass.value]:false;
  if(!name&&names.length>1)return false;
  if(mode!=='fill'||pass.value||(name&&name.value&&name.value!==user))return false;
  function put(el,value){
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(el,value);
    el.dispatchEvent(new Event('input',{bubbles:true}));
    el.dispatchEvent(new Event('change',{bubbles:true}));
  }
  if(name&&!name.value)put(name,user);
  if(!same()||pass.value)return false;
  put(pass,secret);
  return true;
}
