package org.aegis.preview;

import android.app.*;
import android.graphics.*;
import android.graphics.drawable.GradientDrawable;
import android.view.*;
import android.view.inputmethod.InputMethodManager;
import android.webkit.WebView;
import android.widget.*;
import android.text.*;
import java.util.*;

final class BrowserUI {
 final Main a;
 static final int INK=0xff031719, TILE=0xff093538, TEXT=0xffc6f5f4, MINT=0xff98f6e9, MUTED=0xff8bb6b8;
 BrowserUI(Main a){this.a=a;}
 int d(int v){return a.dp(v);}
 GradientDrawable bg(int color,int radius){
   GradientDrawable g=new GradientDrawable();g.setColor(color);g.setCornerRadius(d(radius));return g;
 }
 Button icon(String kind,String label,View.OnClickListener click){
   Button b=new Button(a){
     final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);
     @Override protected void onDraw(Canvas c){
       c.save();c.translate(getWidth()/2f,getHeight()/2f);
       float u=getResources().getDisplayMetrics().density;c.scale(u,u);
       p.setColor(kind.equals("plus")?INK:TEXT);p.setStyle(Paint.Style.STROKE);
       p.setStrokeWidth(1.85f);p.setStrokeCap(Paint.Cap.ROUND);p.setStrokeJoin(Paint.Join.ROUND);
       if(isPressed())c.drawColor(0x224fbeb6);
       switch(kind){
        case "tabs":
         c.drawRoundRect(-10,-10,10,10,4,4,p);p.setStyle(Paint.Style.FILL);
         p.setTypeface(Typeface.DEFAULT_BOLD);p.setTextAlign(Paint.Align.CENTER);p.setTextSize(10);
         c.drawText(getText().toString(),0,3.5f,p);break;
        case "home":line(c,p,-10,-2,0,-10,10,-2,10,10,3,10,3,0,-3,0,-3,10,-10,10,-10,-2);break;
        case "mark":line(c,p,-7,-10,7,-10,7,10,0,5,-7,10,-7,-10);break;
        case "search":c.drawCircle(-2,-2,8,p);c.drawLine(4,4,10,10,p);break;
        case "dots":p.setStyle(Paint.Style.FILL);for(int i=-7;i<=7;i+=7)c.drawCircle(0,i,2,p);break;
        case "site":c.drawCircle(-6,-5,3,p);c.drawCircle(6,5,3,p);c.drawLine(-3,-5,9,-5,p);c.drawLine(-9,5,3,5,p);break;
        case "close":c.drawLine(-6,-6,6,6,p);c.drawLine(-6,6,6,-6,p);break;
        case "list":for(int y=-7;y<=7;y+=7)c.drawLine(-8,y,8,y,p);break;
        case "grid":for(int x:new int[]{-9,2})for(int y:new int[]{-9,2})c.drawRoundRect(x,y,x+7,y+7,1,1,p);break;
        case "plus":c.drawLine(-10,0,10,0,p);c.drawLine(0,-10,0,10,p);break;
        case "refresh":c.drawArc(-8,-8,8,8,35,278,false,p);line(c,p,6,-10,6,-5,1,-5);break;
       }
       c.restore();
     }
   };
   b.setMinWidth(0);b.setMinimumWidth(0);b.setPadding(0,0,0,0);b.setBackgroundColor(0);
   b.setContentDescription(label);b.setTooltipText(label);b.setOnClickListener(click);return b;
 }
 static void line(Canvas c,Paint p,float...v){
   Path path=new Path();path.moveTo(v[0],v[1]);
   for(int i=2;i<v.length;i+=2)path.lineTo(v[i],v[i+1]);c.drawPath(path,p);
 }
 void address(LinearLayout top){
   LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,d(48));
   lp.setMargins(d(9),d(5),d(9),d(6));top.setLayoutParams(lp);
   top.setGravity(Gravity.CENTER_VERTICAL);top.setBackground(bg(TILE,16));
   top.addView(icon("site","Site information",v->siteInfo()),d(48),d(48));
 }
 void siteInfo(){
   String host=a.hostOf(a.web.getUrl());
   if(host.isEmpty())return;
   new AlertDialog.Builder(a).setTitle(host)
     .setMessage("HTTPS"+(a.store.getBoolean("shieldOff:"+host,false)||!a.block?"  ·  Shield paused":"  ·  Shield enabled")+
       (a.privacyChoice("cookieRule")==2?"\nAll cookies blocked":a.privacyChoice("cookieRule")==1?"\nThird-party cookies allowed":"\nThird-party cookies blocked")+
       (a.storageAllowed(a.web.getUrl())?"\nSite storage enabled":"\nSite storage disabled"))
     .setNegativeButton("Close",null).setNeutralButton("Settings",(x,i)->a.settings())
     .setPositiveButton("Shield",(x,i)->a.shield()).show();
 }
 void finishBar(LinearLayout top){
   a.bar.setBackgroundColor(0);a.bar.setTextColor(TEXT);a.bar.setHintTextColor(MUTED);
   a.bar.setPadding(0,0,0,0);a.bar.setTextSize(16);a.bar.setHighlightColor(0xff216a69);
   ImageButton shield=new ImageButton(a);
   shield.setImageDrawable(a.getDrawable(a.getApplicationInfo().icon));shield.setBackgroundColor(0);
   shield.setPadding(d(10),d(10),d(10),d(10));shield.setScaleType(ImageView.ScaleType.FIT_CENTER);
   shield.setContentDescription("Aevora Shield");shield.setOnClickListener(v->a.shield());
   top.addView(shield,d(48),d(48));
   top.addView(icon("refresh","Reload",v->a.web.reload()),d(48),d(48));
 }
 void bottom(LinearLayout row,View.OnClickListener menu){
   row.setPadding(d(5),0,d(5),0);row.setBackgroundColor(INK);
   Button marks=icon("mark","Bookmarks. Hold to save this page",v->a.bookmarks());
   marks.setOnLongClickListener(v->{a.saveLink(a.web.getUrl(),a.web.getTitle());return true;});
   Button search=icon("search","Search or enter address",v->{
     a.bar.requestFocus();a.bar.selectAll();
     a.bar.post(()->a.getSystemService(InputMethodManager.class).showSoftInput(a.bar,InputMethodManager.SHOW_IMPLICIT));
   });
   for(Button b:new Button[]{icon("home","Home",v->a.loadHome()),marks,search,a.tabButton,icon("dots","Menu",menu)})
     row.addView(b,new LinearLayout.LayoutParams(0,d(54),1));
 }
 TextView text(String value,int size,int color){
   TextView t=new TextView(a);t.setText(value);t.setTextSize(size);t.setTextColor(color);
   t.setSingleLine();t.setEllipsize(TextUtils.TruncateAt.END);t.setGravity(Gravity.CENTER_VERTICAL);return t;
 }
 // Keep only small in-memory previews, and omit common sign-in and account screens.
 final Map<WebView,Bitmap> previews=new LinkedHashMap<WebView,Bitmap>(16,0.75f,true){
   protected boolean removeEldestEntry(Map.Entry<WebView,Bitmap> entry){return size()>12;}
 };
 void capture(WebView w){
   previews.remove(w);
   String url=w.getUrl();
   if(!a.store.getBoolean("gridTabs",true)||!a.store.getBoolean("tabPreview",true)||url==null||w.getWidth()<2||w.getHeight()<2||
      url.toLowerCase(Locale.ROOT).matches(".*(login|sign.in|signin|accounts|oauth|password|checkout|banking|auth/).*"))return;
   try{
     Bitmap bmp=Bitmap.createBitmap(270,320,Bitmap.Config.RGB_565);
     Canvas c=new Canvas(bmp);c.drawColor(INK);
     float scale=270f/w.getWidth();c.scale(scale,scale);c.translate(-w.getScrollX(),-w.getScrollY());
     w.draw(c);previews.put(w,bmp);
   }catch(RuntimeException ignored){}
 }
 void switcher(){
   capture(a.web);
   Dialog dialog=new Dialog(a,android.R.style.Theme_Material_NoActionBar);
   Window window=dialog.getWindow();window.addFlags(WindowManager.LayoutParams.FLAG_SECURE);
   window.setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_STATE_ALWAYS_HIDDEN|WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
   LinearLayout root=new LinearLayout(a);root.setOrientation(LinearLayout.VERTICAL);root.setBackgroundColor(INK);
   root.setOnApplyWindowInsetsListener((v,i)->{v.setPadding(d(12)+i.getSystemWindowInsetLeft(),i.getSystemWindowInsetTop(),d(12)+i.getSystemWindowInsetRight(),i.getSystemWindowInsetBottom());return i;});
   LinearLayout head=new LinearLayout(a);head.setGravity(Gravity.CENTER_VERTICAL);root.addView(head);
   TextView title=text("Tabs",20,TEXT);title.setTypeface(Typeface.DEFAULT_BOLD);
   head.addView(title,new LinearLayout.LayoutParams(0,d(56),1));
   EditText query=new EditText(a);query.setSingleLine();query.setHint("Search your tabs");query.setBackground(bg(TILE,24));
   query.setPadding(d(18),0,d(18),0);query.setTextSize(16);query.setHintTextColor(MUTED);query.setTextColor(TEXT);
   query.setImeOptions(android.view.inputmethod.EditorInfo.IME_FLAG_NO_PERSONALIZED_LEARNING);
   root.addView(query,-1,d(48));
   ScrollView scroll=new ScrollView(a);root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
   LinearLayout rows=new LinearLayout(a);rows.setOrientation(LinearLayout.VERTICAL);scroll.addView(rows);
   class Cards implements Runnable{
    boolean grid=a.store.getBoolean("gridTabs",true);
    public void run(){
     rows.removeAllViews();title.setText("Tabs  ·  "+a.tabs.size());
     String term=query.getText().toString().trim().toLowerCase(Locale.ROOT);
     LinearLayout row=null;int n=0;
     for(WebView w:new ArrayList<>(a.tabs)){
       String host=a.hostOf(w.getUrl()),name=w.getTitle();
       if(name==null||name.startsWith("https://")||name.trim().isEmpty())name=host.isEmpty()?"New tab":host;
       name=name.replaceAll("[\\p{Cntrl}\\p{Cf}]"," ");
       if(!(name+" "+host).toLowerCase(Locale.ROOT).contains(term))continue;
       if(!grid||n%2==0){row=new LinearLayout(a);rows.addView(row);}
       n++;
       boolean active=w==a.web;
       LinearLayout card=new LinearLayout(a);card.setOrientation(LinearLayout.VERTICAL);
       card.setBackground(bg(active?MINT:TILE,22));card.setPadding(d(4),0,d(4),d(4));
       LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(0,-2,1);lp.setMargins(d(4),d(12),d(4),0);row.addView(card,lp);
       card.setOnClickListener(v->{dialog.dismiss();a.selectTab(w);});
       LinearLayout cap=new LinearLayout(a);cap.setGravity(Gravity.CENTER_VERTICAL);card.addView(cap);
       Bitmap favicon=a.icons.get(host);
       if(favicon!=null){ImageView iv=new ImageView(a);iv.setImageBitmap(favicon);cap.addView(iv,d(20),d(20));}
       TextView label=text(name,14,active?INK:TEXT);label.setPadding(d(6),0,0,0);
       cap.addView(label,new LinearLayout.LayoutParams(0,d(48),1));
       Button close=icon("close","Close "+name,v->{a.closeTab(w);run();});
       if(active)close.setBackground(bg(0xff196062,23));cap.addView(close,d(46),d(46));
       Bitmap bmp=previews.get(w);
       if(grid&&bmp!=null){
         ImageView image=new ImageView(a);image.setBackground(bg(INK,18));image.setClipToOutline(true);
         image.setImageBitmap(bmp);image.setScaleType(ImageView.ScaleType.CENTER_CROP);
         card.addView(image,-1,d(165));
       }else{
         TextView site=text(host,13,MUTED);site.setGravity(Gravity.CENTER);site.setBackground(bg(INK,16));card.addView(site,-1,d(grid?165:34));
       }
     }
     if(grid&&n%2==1)row.addView(new Space(a),new LinearLayout.LayoutParams(0,1,1));
     if(!term.isEmpty())title.setText("Tabs  ·  "+n+" / "+a.tabs.size());
     if(n==0)rows.addView(text("No matching tabs",16,MUTED),-1,d(64));
    }
   }
   Cards cards=new Cards();
   for(String type:new String[]{"grid","list"}){
     Button choice=icon(type,type+" view",v->{cards.grid=type.equals("grid");if(!cards.grid)previews.clear();a.store.edit().putBoolean("gridTabs",cards.grid).apply();cards.run();});
     head.addView(choice,d(48),d(48));
   }
   head.addView(icon("close","Return to page",v->dialog.dismiss()),d(48),d(48));
   query.addTextChangedListener(new TextWatcher(){
     public void beforeTextChanged(CharSequence s,int i,int j,int k){}
     public void onTextChanged(CharSequence s,int i,int j,int k){}
     public void afterTextChanged(Editable e){cards.run();scroll.scrollTo(0,0);}
   });
   LinearLayout foot=new LinearLayout(a);foot.setGravity(Gravity.CENTER);foot.setPadding(0,d(10),0,d(10));root.addView(foot);
   Button plus=icon("plus","New tab",v->{dialog.dismiss();a.newTab(a.homepage());});
   plus.setBackground(bg(MINT,17));foot.addView(plus,d(52),d(52));
   cards.run();dialog.setContentView(root);dialog.show();
 }
}
