// Copyright © 2026 Randall Coulter — GPL-3.0
package org.aegis.preview;
import android.app.*;
import android.content.Intent;
import android.net.Uri;
import android.os.*;
import android.util.AtomicFile;
import android.view.*;
import android.widget.*;
import android.text.InputType;
import org.json.*;
import java.io.*;
import java.util.*;
import java.nio.charset.StandardCharsets;

final class Passwords {
 final Main a;
 final AtomicFile file;
 final String site;
 final Handler handler=new Handler(Looper.getMainLooper());
 final ArrayList<AlertDialog> dialogs=new ArrayList<>();
 final Runnable expire=this::lock;
 final LinearLayout box;
 final TextView status;
 final boolean fresh;
 byte[] salt,key;
 JSONArray items;
 EditText user,pass,query;
 LinearLayout list;
 boolean locked;
 int selected=-1;
 Passwords(Main a){
   this.a=a;
   file=new AtomicFile(new File(a.getNoBackupFilesDir(),"passwords-v1.bin"));
   fresh=!file.getBaseFile().exists()&&!new File(file.getBaseFile()+".bak").exists();
   site=PasswordData.site(a.web.getUrl());
   box=new LinearLayout(a);box.setOrientation(LinearLayout.VERTICAL);
   box.setPadding(a.dp(14),a.dp(8),a.dp(14),a.dp(8));
   box.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO_EXCLUDE_DESCENDANTS);
   status=new TextView(a);
 }
 void lock(){
   if(locked)return;
   locked=true;handler.removeCallbacks(expire);
   if(key!=null)Arrays.fill(key,(byte)0);
   items=null;
   for(AlertDialog d:dialogs)d.dismiss();
   if(a.passwords==this)a.passwords=null;
 }
 void show(AlertDialog d){
   if(locked)return;
   dialogs.add(d);
   d.getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
   d.show();
 }
 EditText field(String name,boolean hidden){
   EditText e=new EditText(a);e.setSingleLine();e.setHint(name);
   e.setInputType(InputType.TYPE_CLASS_TEXT|(hidden?InputType.TYPE_TEXT_VARIATION_PASSWORD:InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS));
   e.setSaveEnabled(false);box.addView(e);return e;
 }
 Button button(String name,Runnable fn){
   Button b=new Button(a);b.setText(name);b.setAllCaps(false);
   b.setOnClickListener(v->{if(!locked)fn.run();});box.addView(b);return b;
 }
 static final String ALIAS="aegis.autofill.v1";
 android.content.SharedPreferences local(){return a.getSharedPreferences("device_unlock",0);}
 void forgetDevice(){
   try{
     java.security.KeyStore ks=java.security.KeyStore.getInstance("AndroidKeyStore");ks.load(null);
     if(ks.containsAlias(ALIAS))ks.deleteEntry(ALIAS);
     if(!local().edit().remove("wrapped").commit())throw new IOException();
     status.setText("Device access removed. Your saved logins are unchanged.");
   }catch(Exception e){status.setText("Could not confirm removal. Try again.");}
 }
 void rememberDevice(){
   try{
     String wrapped=a.protect(Base64.getEncoder().encodeToString(key),true,ALIAS);
     if(!local().edit().putString("wrapped",wrapped).commit())throw new IOException();
   }catch(Exception e){Toast.makeText(a,"Device unlock unavailable. Continue using your passphrase.",1).show();}
 }
 void fastFill(){
   handler.postDelayed(expire,120000);
   new Thread(()->{
     byte[] k=null;
     try{
       k=Base64.getDecoder().decode(a.protect(local().getString("wrapped",""),false,ALIAS));
       JSONArray all=new JSONArray(new String(PasswordData.open(k,file.readFully()),StandardCharsets.UTF_8));
       JSONArray matches=new JSONArray();
       for(int i=0;i<all.length();i++){
         JSONArray row=all.getJSONArray(i);
         if(site.equals(row.getString(0)))matches.put(row);
       }
       handler.post(()->{
         if(locked)return;
         if(!site.equals(PasswordData.site(a.web.getUrl()))){lock();return;}
         items=matches;
         if(items.length()==0){Toast.makeText(a,"No saved login here. Choose Save login first.",1).show();lock();return;}
         if(items.length()==1){selected=0;fill();return;}
         String[] labels=new String[items.length()];
         for(int i=0;i<labels.length;i++)labels[i]=items.optJSONArray(i).optString(1);
         AlertDialog picker=new AlertDialog.Builder(a).setTitle(site).setItems(labels,(d,i)->{selected=i;fill();}).setNegativeButton("Cancel",null).create();
         picker.setOnDismissListener(d->lock());show(picker);
       });
     }catch(Exception e){handler.post(()->{
       if(!locked){handler.removeCallbacks(expire);startManual(null);status.setText("Device unlock unavailable. Use your passphrase for "+site);}
     });}finally{if(k!=null)Arrays.fill(k,(byte)0);}
   }).start();
 }
 void start(Uri source){
   if(quickMode==1&&!fresh&&!site.isEmpty()&&local().contains("wrapped"))fastFill();
   else startManual(source);
 }
 void startManual(Uri source){

   ScrollView scroll=new ScrollView(a);scroll.addView(box);
   box.addView(status);
   status.setText(fresh?"Create a master passphrase of 14+ characters. No recovery.":"Unlock your local passwords.");
   if(quickMode!=0)status.append("\n"+(quickMode==1?"Fill login for ":"Review and save typed login for ")+site);
   EditText first=field("Master passphrase",true),again=fresh?field("Confirm",true):null;
   CheckBox remember=new CheckBox(a);
   remember.setText("Remember this device for Autofill. Anyone using this unlocked phone can fill saved logins.");
   box.addView(remember);
   if(local().contains("wrapped"))button("Forget this device",()->{remember.setChecked(false);forgetDevice();});
   Button go=button(fresh?"Create vault":"Unlock",()->{});
   go.setOnClickListener(v->{
     if(locked)return;
     String text=first.getText().toString();
     if(fresh&&(text.length()<14||!text.equals(again.getText().toString()))){status.setText("Use 14+ characters and match both entries.");return;}
     first.setText("");if(fresh)again.setText("");
     go.setEnabled(false);status.setText("Unlocking…");
     new Thread(()->{
       try{
         byte[] raw=fresh?null:file.readFully();
         byte[] s=fresh?PasswordData.bytes(16):Arrays.copyOf(raw,16);
         byte[] k=PasswordData.derive(text.toCharArray(),s);
         JSONArray values=fresh?new JSONArray():new JSONArray(new String(PasswordData.open(k,raw),StandardCharsets.UTF_8));
         handler.post(()->{
           if(locked){Arrays.fill(k,(byte)0);return;}
           key=k;salt=s;items=values;
           if(fresh&&!commit(values)){go.setEnabled(true);return;}
           if(remember.isChecked())rememberDevice();
           build(source);
         });
       }catch(Exception ex){handler.post(()->{go.setEnabled(true);status.setText("Incorrect passphrase or unreadable vault.");});}
     }).start();
   });
   AlertDialog d=new AlertDialog.Builder(a).setTitle("Aevora passwords").setView(scroll).setNegativeButton("Lock",null).create();
   d.setOnDismissListener(x->lock());show(d);
   handler.postDelayed(expire,120000);
 }
 boolean commit(JSONArray next){
   FileOutputStream out=null;
   try{
     byte[] data=PasswordData.seal(key,salt,next.toString().getBytes(StandardCharsets.UTF_8));
     out=file.startWrite();out.write(data);file.finishWrite(out);
     items=next;return true;
   }catch(Exception ex){if(out!=null)file.failWrite(out);status.setText("Could not save the vault.");return false;}
 }
 void confirm(String message,Runnable action){
   show(new AlertDialog.Builder(a).setTitle("Passwords").setMessage(message).setNegativeButton("Cancel",null)
     .setPositiveButton("Confirm",(d,i)->{if(!locked)action.run();}).create());
 }
 void build(Uri source){
   box.removeAllViews();box.addView(status);
   status.setText("Local only • Locks after two minutes or on app switch.");
   TextView host=new TextView(a);host.setText(site.isEmpty()?"Open an HTTPS login page to save or fill.":site);box.addView(host);
   button("Import browser CSV",()->{
     Intent pick=new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*");
     lock();
     try{a.startActivityForResult(pick,712);}catch(Exception e){Toast.makeText(a,"File picker unavailable",0).show();}
   });
   user=field("Username",false);pass=field("Password",true);
   button("Generate password",()->{
     String alphabet="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%_-";
     StringBuilder value=new StringBuilder();
     for(int i=0;i<24;i++)value.append(alphabet.charAt(PasswordData.random.nextInt(alphabet.length())));
     pass.setText(value);status.setText("Generated. Save before using.");
   });
   button("Show / hide password",()->pass.setTransformationMethod(pass.getTransformationMethod()==null?android.text.method.PasswordTransformationMethod.getInstance():null));
   button("New login",()->{selected=-1;user.setText("");pass.setText("");});
   button("Save for current site",this::save);
   button("Fill selected login",this::fill);
   button("Delete selected login",()->{
     int index=selected;
     if(index>=0)confirm("Delete selected login?",()->{
       JSONArray next=new JSONArray();
       for(int i=0;i<items.length();i++)if(i!=index)next.put(items.opt(i));
       if(commit(next)){selected=-1;user.setText("");pass.setText("");refresh();}
     });
   });
   query=field("Search site or username",false);
   button("Search saved logins",this::refresh);
   list=new LinearLayout(a);list.setOrientation(LinearLayout.VERTICAL);box.addView(list);refresh();
   if(source!=null)read(source);else if(quickMode!=0)quickAction();
 }
 void refresh(){
   list.removeAllViews();String term=query.getText().toString().toLowerCase(Locale.ROOT);
   for(int i=0;i<items.length();i++){
     JSONArray r=items.optJSONArray(i);
     String label=r.optString(0)+"\n"+r.optString(1);
     if(!label.toLowerCase(Locale.ROOT).contains(term))continue;
     int index=i;
     Button b=new Button(a);b.setAllCaps(false);b.setText(label);list.addView(b);
     b.setOnClickListener(v->{selected=index;user.setText(r.optString(1));pass.setText(r.optString(2));
       status.setText("Selected "+r.optString(0));user.requestFocus();});
     if(list.getChildCount()>=50){status.setText("Showing first 50 matches. Refine your search.");break;}
   }
 }
 void save(){
   String u=user.getText().toString().trim(),p=pass.getText().toString();
   if(site.isEmpty()||!site.equals(PasswordData.site(a.web.getUrl()))||u.isEmpty()||p.isEmpty()||(selected>=0&&!site.equals(items.optJSONArray(selected).optString(0)))){
     status.setText("Check the site and fields. Choose New login for a different site.");return;
   }
   JSONArray next=new JSONArray();
   for(int i=0;i<items.length();i++){
     JSONArray r=items.optJSONArray(i);
     if(!site.equals(r.optString(0))||!u.equals(r.optString(1)))next.put(r);
   }
   boolean replace=next.length()!=items.length();
   next.put(new JSONArray().put(site).put(u).put(p));
   Runnable action=()->{if(commit(next)){selected=next.length()-1;status.setText("Saved locally.");refresh();if(quickMode==2)lock();}};
   if(replace)confirm("Replace saved password?",action);else action.run();
 }
 int quickMode;
 void quickAction(){
   if(site.isEmpty()||!site.equals(PasswordData.site(a.web.getUrl())))return;
   query.setText(site);refresh();
   if(quickMode==1){
     int found=-1;
     for(int i=0;i<items.length();i++){
       if(!site.equals(items.optJSONArray(i).optString(0)))continue;
       if(found>=0){status.setText("Select your account below, then choose Fill.");return;}
       found=i;
     }
     if(found<0){status.setText("No matching login. Enter your login on the page and choose Save login.");return;}
     selected=found;fill();
   }else if(quickMode==2){
     a.web.evaluateJavascript("("+a.loginCode+")("+JSONObject.quote(site)+",null,null,'save')",result->{
       if(locked||!site.equals(PasswordData.site(a.web.getUrl())))return;
       try{
         JSONArray pair=new JSONArray(result);
         if(pair.length()!=2)throw new IllegalArgumentException();
         user.setText(pair.getString(0));pass.setText(pair.getString(1));
         confirm("Save this login locally for "+site+"?",this::save);
       }catch(Exception e){status.setText("Enter both fields before choosing Save login, or save manually here.");}
     });
   }
 }
 void fill(){
   JSONArray r=items.optJSONArray(selected);
   if(r==null||site.isEmpty()||!site.equals(r.optString(0))||!site.equals(PasswordData.site(a.web.getUrl()))){
     if(user==null){lock();return;}status.setText("Select a login for the current HTTPS site.");return;
   }
   try(BufferedReader in=new BufferedReader(new InputStreamReader(a.getAssets().open("fill.js"),"UTF-8"))){
     StringBuilder js=new StringBuilder("(");String line;
     while((line=in.readLine())!=null)js.append(line).append('\n');
     js.append(")(").append(JSONObject.quote(site)).append(",").append(JSONObject.quote(r.optString(1))).append(",").append(JSONObject.quote(r.optString(2))).append(")");
     lock();
     a.web.evaluateJavascript(js.toString(),value->Toast.makeText(a,"true".equals(value)?"Login filled":"No matching visible login form",0).show());
   }catch(Exception e){status.setText("Could not fill login.");}
 }
 void read(Uri uri){
   Set<String> seen=new HashSet<>();
   for(int i=0;i<items.length();i++){
     JSONArray r=items.optJSONArray(i);seen.add(r.optString(0)+"\n"+r.optString(1));
   }
   JSONArray before=items;
   status.setText("Reading export…");
   new Thread(()->{
     try(InputStream in=a.getContentResolver().openInputStream(uri)){
       PasswordData.Batch batch=PasswordData.read(in,seen);
       handler.post(()->{
         if(locked)return;
         if(batch.added.isEmpty()){status.setText("No new logins. Skipped "+batch.skipped);return;}
         confirm("Add "+batch.added.size()+" HTTPS logins? Skipped "+batch.skipped+" duplicate or unsupported rows. Existing passwords stay unchanged.",()->{
           if(items!=before){status.setText("Vault changed. Import again.");return;}
           JSONArray next=new JSONArray();
           for(int i=0;i<items.length();i++)next.put(items.opt(i));
           for(String[] r:batch.added)next.put(new JSONArray().put(r[0]).put(r[1]).put(r[2]));
           if(commit(next)){refresh();status.setText("Imported "+batch.added.size()+". Remove the unencrypted CSV after verification.");}
         });
       });
     }catch(Exception e){handler.post(()->status.setText("Choose a UTF-8 CSV under 8 MB with url, username and password columns."));}
   }).start();
 }
}
