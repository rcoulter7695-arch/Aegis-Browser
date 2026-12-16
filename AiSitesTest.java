package org.aegis.preview;
public class AiSitesTest {
 public static void main(String[] args){
   assert AiSites.root("https://chatgpt.com/").equals("chatgpt.com");
   assert AiSites.root("https://claude.ai.evil.invalid/").isEmpty();
   assert AiSites.allow("claude.ai","https://statsig.anthropic.com/v1/initialize");
   assert !AiSites.allow("chatgpt.com","https://statsig.anthropic.com/v1/initialize");
   assert !AiSites.allow("claude.ai","https://statsig.anthropic.com:9000/");
   assert !AiSites.allow("claude.ai","https://statsig.anthropic.com.invalid/");
   assert !AiSites.allow("","https://challenges.cloudflare.com/");
   System.out.println("Android site selection passed");
 }
}
