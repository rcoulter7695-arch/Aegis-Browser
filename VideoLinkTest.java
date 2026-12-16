package org.aegis.preview;
public class VideoLinkTest { public static void main(String[] a){String ref="https://www.youtube.com/watch?v=jNQXAC9IVRw"; assert ref.equals(VideoLink.clean("https://youtu.be/jNQXAC9IVRw?si=remove")); assert ref.equals(VideoLink.clean(ref+"&list=42")); assert VideoLink.clean("https://youtube.com.evil/watch?v=jNQXAC9IVRw")==null; System.out.println("Passed");}}
