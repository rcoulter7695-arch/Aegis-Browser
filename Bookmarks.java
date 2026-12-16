// Copyright © 2026 Randall Coulter — GPL-3.0
package org.aegis.preview;
import android.app.*;
import android.content.*;
import android.graphics.*;
import android.graphics.drawable.*;
import android.net.Uri;
import android.text.*;
import android.view.*;
import android.view.inputmethod.*;
import android.widget.*;
import java.util.*;

final class Bookmarks extends LinearLayout {
 final Main a;
 final SharedPreferences prefs;
 final int bg=0xff031619,fg=0xffd3f7f6,muted=0xff8db9bc,mint=0xff47e4d7;
 final EditText search;
 final TextView heading,empty;
 final ListView list;
 final Entries adapter=new Entries();
 final ArrayList<Object> shown=new ArrayList<>();
 String folder;
 Shelf shelf;
 int order;
 int dp(int n){return a.dp(n);}
 GradientDrawable shape(int color,int radius){
   GradientDrawable d=new GradientDrawable();d.setColor(color);d.setCornerRadius(dp(radius));return d;
 }
 TextView label(int size,int color){
   TextView t=new TextView(a);t.setTextSize(size);t.setTextColor(color);t.setSingleLine();
   t.setEllipsize(TextUtils.TruncateAt.END);t.setGravity(Gravity.CENTER_VERTICAL);return t;
 }
 void tool(LinearLayout parent,String symbol,String desc,OnClickListener fn){
   Symbol v=new Symbol(symbol);v.setContentDescription(desc);v.setOnClickListener(fn);v.setFocusable(true);
   v.setBackgroundResource(android.R.drawable.list_selector_background);
   parent.addView(v,dp(48),dp(48));
 }
 Bookmarks(Main context){
   super(context);a=context;prefs=a.store;
   setOrientation(VERTICAL);setBackgroundColor(bg);setFocusableInTouchMode(true);
   setOnApplyWindowInsetsListener((v,i)->{
     setPadding(i.getSystemWindowInsetLeft(),i.getSystemWindowInsetTop(),i.getSystemWindowInsetRight(),i.getSystemWindowInsetBottom());return i;});
   LinearLayout top=new LinearLayout(a);top.setGravity(Gravity.CENTER_VERTICAL);top.setPadding(dp(4),0,dp(4),0);
   addView(top,-1,dp(60));
   tool(top,"back","Back",v->back());
   heading=label(20,fg);heading.setTypeface(Typeface.create("sans-serif-medium",0));
   top.addView(heading,new LayoutParams(0,-1,1));
   tool(top,"sort","Sort bookmarks",v->sort());
   tool(top,"add","New folder",v->folderName(null));
   tool(top,"more","More options",v->options(v));
   search=new EditText(a);search.setTextSize(16);search.setSingleLine();search.setHintTextColor(muted);
   search.setTextColor(fg);search.setBackground(shape(0xff093338,13));search.setPadding(dp(16),0,dp(12),0);
   search.setImportantForAutofill(IMPORTANT_FOR_AUTOFILL_NO);
   search.setImeOptions(EditorInfo.IME_ACTION_SEARCH|EditorInfo.IME_FLAG_NO_PERSONALIZED_LEARNING);
   search.setOnEditorActionListener((v,id,ev)->{hideKeys();return true;});
   LayoutParams box=new LayoutParams(-1,dp(50));box.setMargins(dp(16),dp(4),dp(16),dp(12));addView(search,box);
   list=new ListView(a);list.setDivider(null);list.setDividerHeight(0);
   list.setAdapter(adapter);list.setPadding(dp(6),0,dp(6),dp(14));list.setClipToPadding(false);
   list.setOnItemClickListener((parent,v,pos,id)->open(shown.get(pos)));
   list.setOnItemLongClickListener((parent,v,pos,id)->{actions(v,shown.get(pos));return true;});
   empty=label(16,muted);empty.setSingleLine(false);empty.setGravity(Gravity.CENTER);empty.setPadding(dp(32),0,dp(32),0);
   addView(list,new LayoutParams(-1,0,1));addView(empty,new LayoutParams(-1,0,1));list.setEmptyView(empty);
   search.addTextChangedListener(new TextWatcher(){
     public void beforeTextChanged(CharSequence s,int start,int count,int after){}
     public void onTextChanged(CharSequence s,int start,int before,int count){}
     public void afterTextChanged(Editable e){if(shelf!=null)render();}
   });
 }
 void showRoot(){
   order=prefs.getInt("bookOrder",0);folder=null;search.setText("");refresh();requestFocus();requestApplyInsets();hideKeys();
 }
 void refresh(){
   shelf=new Shelf(prefs.getAll());
   if(!ALL.equals(folder)&&!shelf.counts.containsKey(folder))folder=null;
   render();
 }
 void render(){
   String q=search.getText().toString().trim();
   heading.setText(folder==null?"Bookmarks":folder);
   search.setHint(folder==null?"Search your bookmarks":"Search this folder");
   shown.clear();
   if(folder==null&&q.isEmpty())shown.addAll(shelf.counts.keySet());
   else shown.addAll(shelf.filter(ALL.equals(folder)?null:folder,q,order));
   empty.setText(q.isEmpty()?"No bookmarks here yet.\nUse the star while browsing to save a page.":"No bookmarks match your search.");
   adapter.notifyDataSetChanged();list.setSelection(0);
 }
 void hideKeys(){((InputMethodManager)a.getSystemService(Context.INPUT_METHOD_SERVICE)).hideSoftInputFromWindow(search.getWindowToken(),0);search.clearFocus();}
 void close(){hideKeys();setVisibility(GONE);a.browser.setVisibility(VISIBLE);a.browser.requestApplyInsets();a.web.requestFocus();}
 void back(){
   if(search.length()>0){search.setText("");hideKeys();}
   else if(folder!=null){folder=null;hideKeys();render();}
   else close();
 }
 void open(Object obj){
   if(obj instanceof String){folder=(String)obj;hideKeys();render();return;}
   String url=((Shelf.Entry)obj).url;
   if(a.ready&&a.safe(Uri.parse(url))){close();a.web.loadUrl(url);}
   else Toast.makeText(a,"Cannot open this link",0).show();
 }
 void sort(){
   new AlertDialog.Builder(a).setTitle("Sort bookmarks").setSingleChoiceItems(new String[]{"Name A–Z","Name Z–A","Website"},order,(d,i)->{
     order=i;prefs.edit().putInt("bookOrder",i).apply();d.dismiss();
     if(folder==null&&search.length()==0)folder=ALL;render();
   }).show();
 }
 static final String ALL="All bookmarks";
 void options(View v){
   PopupMenu m=new PopupMenu(a,v);
   for(String s:new String[]{"All bookmarks","Import HTML","Close bookmarks"})m.getMenu().add(s);
   m.setOnMenuItemClickListener(item->{
     String op=item.getTitle().toString();
     if(op.equals(ALL)){folder=ALL;search.setText("");render();}
     else if(op.equals("Import HTML"))a.chooseExport();else close();return true;
   });m.show();
 }
 void folderName(String old){
   EditText f=new EditText(a);f.setSingleLine();f.setHint("Folder name");f.setFilters(new InputFilter[]{new InputFilter.LengthFilter(48)});
   if(old!=null)f.setText(old);
   AlertDialog d=new AlertDialog.Builder(a).setTitle(old==null?"New folder":"Rename folder").setView(f)
     .setNegativeButton("Cancel",null).setPositiveButton("Save",null).show();
   d.getButton(-1).setOnClickListener(v->{
     String name=f.getText().toString().trim();
     if(name.isEmpty()||name.equalsIgnoreCase(ALL)||name.equalsIgnoreCase(Shelf.IMPORTED)){f.setError("Choose a different name");return;}
     for(String row:shelf.counts.keySet())if(!row.equals(old)&&row.equalsIgnoreCase(name)){f.setError("Name already used");return;}
     SharedPreferences.Editor ed=prefs.edit();
     if(old!=null){ed.remove("folder:"+old);for(Shelf.Entry e:shelf.entries)if(old.equals(e.folder))ed.putString("place:"+e.url,name);}
     ed.putBoolean("folder:"+name,true).apply();d.dismiss();folder=null;search.setText("");refresh();
   });
 }
 void actions(View view,Object obj){
   PopupMenu m=new PopupMenu(a,view);
   if(obj instanceof String){
     String f=(String)obj;
     if(Shelf.DEFAULTS.contains(f)||Shelf.IMPORTED.equals(f)){open(obj);return;}
     m.getMenu().add("Rename folder");m.getMenu().add("Delete folder");
     m.setOnMenuItemClickListener(i->{
       if(i.getTitle().toString().startsWith("Rename"))folderName(f);
       else new AlertDialog.Builder(a).setTitle("Delete folder?").setMessage("Its bookmarks will move to Other bookmarks.")
         .setNegativeButton("Cancel",null).setPositiveButton("Delete",(d,k)->{
           SharedPreferences.Editor editor=prefs.edit().remove("folder:"+f);
           for(Shelf.Entry e:shelf.entries)if(f.equals(e.folder))editor.putString("place:"+e.url,Shelf.OTHER);
           editor.apply();refresh();
         }).show();
       return true;
     });
   }else{
     Shelf.Entry e=(Shelf.Entry)obj;
     for(String s:new String[]{"Open","Edit bookmark","Move to folder","Copy link","Delete"})m.getMenu().add(s);
     m.getMenu().add(prefs.contains("quick:"+e.url)?"Remove from Quick access":"Add to Quick access");
     m.setOnMenuItemClickListener(i->{
       switch(i.getTitle().toString()){
         case "Add to Quick access":prefs.edit().putLong("quick:"+e.url,System.currentTimeMillis()).apply();break;
         case "Remove from Quick access":prefs.edit().remove("quick:"+e.url).apply();break;
         case "Open":open(e);break;
         case "Edit bookmark":a.saveLink(e.url,e.name);break;
         case "Move to folder":
           String[] folders=shelf.counts.keySet().toArray(new String[0]);
           new AlertDialog.Builder(a).setTitle("Move to folder").setItems(folders,(d,k)->{
             prefs.edit().putString("place:"+e.url,folders[k]).apply();refresh();
           }).show();break;
         case "Copy link":((android.content.ClipboardManager)a.getSystemService(Context.CLIPBOARD_SERVICE)).setPrimaryClip(ClipData.newPlainText("Bookmark",e.url));break;
         case "Delete":new AlertDialog.Builder(a).setTitle("Delete bookmark?").setMessage(e.name)
           .setNegativeButton("Cancel",null).setPositiveButton("Delete",(d,k)->{
             prefs.edit().remove("link:"+e.url).remove("place:"+e.url).remove("quick:"+e.url).apply();refresh();
           }).show();break;
       }return true;
     });
   }
   m.show();
 }
 class Symbol extends View {
   final String type;
   Symbol(String t){super(Bookmarks.this.a);type=t;}
   protected void onDraw(Canvas c){
     Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);p.setColor(muted);p.setStrokeWidth(2);p.setStrokeCap(Paint.Cap.ROUND);
     c.save();c.translate(getWidth()/2f,getHeight()/2f);c.scale(dp(24)/24f,dp(24)/24f);
     if(type.equals("more")){for(int y=-7;y<=7;y+=7)c.drawCircle(0,y,1.8f,p);}
     if(type.equals("back")){c.drawLine(-8,0,8,0,p);c.drawLine(-8,0,-1,-7,p);c.drawLine(-8,0,-1,7,p);}
     if(type.equals("sort")){for(int i=0;i<3;i++)c.drawLine(-9+3*i,i*5-5,9-3*i,i*5-5,p);}
     if(type.equals("add")){p.setStyle(Paint.Style.STROKE);c.drawRoundRect(-10,-6,10,8,2,2,p);c.drawLine(-8,-8,-3,-8,p);c.drawLine(2,-2,2,4,p);c.drawLine(-1,1,5,1,p);}
     c.restore();
   }
 }
 class Badge extends View {
   String site,group;Bitmap bitmap;
   Badge(){super(Bookmarks.this.a);}
   protected void onDraw(Canvas c){
     Paint p=new Paint(Paint.ANTI_ALIAS_FLAG|Paint.FILTER_BITMAP_FLAG);
     c.save();c.translate(getWidth()/2f,getHeight()/2f);c.scale(dp(50)/50f,dp(50)/50f);
     if(group!=null){
       p.setColor(mint);c.drawCircle(0,0,24,p);p.setColor(0xff055458);
       if(group.equals(Shelf.BAR)||group.equals(Shelf.READ)){
         p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(2.2f);c.drawRoundRect(-10,-9,10,9,2,2,p);
         if(group.equals(Shelf.BAR))c.drawLine(-10,-3,10,-3,p);
         else for(int i=-5;i<=5;i+=5){c.drawLine(-7,i,-5,i,p);c.drawLine(-3,i,7,i,p);}
       }else{c.drawRoundRect(-11,-6,11,9,2,2,p);c.drawRoundRect(-11,-9,-1,0,2,2,p);}
     }else{
       p.setColor(0xff0c3036);c.drawCircle(0,0,23,p);
       if(bitmap!=null&&!bitmap.isRecycled())c.drawBitmap(bitmap,null,new RectF(-13,-13,13,13),p);
       else {p.setColor(Color.HSVToColor(new float[]{(site.hashCode()&0x7fffffff)%360,.40f,1f}));p.setTextAlign(Paint.Align.CENTER);p.setTextSize(21);p.setFakeBoldText(true);c.drawText(site.isEmpty()?"?":site.substring(0,1).toUpperCase(Locale.ROOT),0,7,p);}
     }
     c.restore();
   }
 }
 class Holder extends LinearLayout {
   Badge icon=new Badge();TextView primary=label(17,fg),secondary=label(14,muted);View more;Object value;
   Holder(){
     super(Bookmarks.this.a);setGravity(Gravity.CENTER_VERTICAL);setPadding(dp(10),dp(8),0,dp(8));setMinimumHeight(dp(72));
     addView(icon,dp(50),dp(50));LinearLayout lines=new LinearLayout(a);lines.setOrientation(VERTICAL);
     lines.setPadding(dp(15),0,dp(4),0);lines.addView(primary);lines.addView(secondary);addView(lines,new LayoutParams(0,-2,1));
     tool(this,"more","Options",v->actions(v,value));more=getChildAt(2);more.setFocusable(false);
   }
   void bind(Object o){
     value=o;
     if(o instanceof String){
       String f=(String)o;icon.group=f;primary.setText(f+" ("+shelf.counts.get(f)+")");secondary.setVisibility(GONE);
       more.setVisibility(Shelf.DEFAULTS.contains(f)||Shelf.IMPORTED.equals(f)?GONE:VISIBLE);
     }else{
       Shelf.Entry e=(Shelf.Entry)o;icon.group=null;
       String host=Uri.parse(e.url).getHost();if(host==null)host="";
       icon.site=host.replaceFirst("^www[.]","");icon.bitmap=a.icons.get(host);
       primary.setText(e.name);secondary.setText(host);secondary.setVisibility(VISIBLE);more.setVisibility(VISIBLE);
     }
     more.setContentDescription("Options for "+primary.getText());icon.invalidate();
   }
 }
 class Entries extends BaseAdapter {
   public int getCount(){return shown.size();}
   public Object getItem(int n){return shown.get(n);}
   public long getItemId(int n){return n;}
   public View getView(int pos,View old,ViewGroup parent){Holder h=old==null?new Holder():(Holder)old;h.bind(shown.get(pos));return h;}
 }
}
