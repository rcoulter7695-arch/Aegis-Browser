package org.aegis.preview;
class TrackerTest {
 public static void main(String[] args){
  assert Tracker.block("example.org","px.clarity.ms");
  assert !Tracker.block("example.org","fakeclarity.ms");
  assert !Tracker.block("www.hotjar.com","cdn.hotjar.com");
  assert !Tracker.block("","fullstory.com");
  System.out.println("Tracker cases passed");
 }
}
