// Join JPEG frames and a WAV file into an H.264/AAC MP4 with macOS's own encoder.
//   clang -fobjc-arc -O2 video/encode.m -o ENCODER -framework Foundation -framework AVFoundation
//         -framework CoreMedia -framework CoreVideo -framework CoreGraphics -framework ImageIO
//   ENCODER FRAME_DIR FPS audio.wav out.mp4
#import <AVFoundation/AVFoundation.h>
#import <ImageIO/ImageIO.h>
int main(int argc, char **argv) { @autoreleasepool {
  NSString *dir = @(argv[1]), *out = @(argv[4]); int fps = atoi(argv[2]); NSFileManager *fm = NSFileManager.defaultManager;
  NSArray *files = [[[fm contentsOfDirectoryAtPath:dir error:nil] filteredArrayUsingPredicate:[NSPredicate predicateWithFormat:@"self ENDSWITH '.jpg'"]] sortedArrayUsingSelector:@selector(compare:)];
  [fm removeItemAtPath:out error:nil]; NSError *err = nil;
  AVAssetWriter *w = [AVAssetWriter assetWriterWithURL:[NSURL fileURLWithPath:out] fileType:AVFileTypeMPEG4 error:&err]; w.shouldOptimizeForNetworkUse = YES;
  AVAssetWriterInput *v = [AVAssetWriterInput assetWriterInputWithMediaType:AVMediaTypeVideo outputSettings:@{AVVideoCodecKey: AVVideoCodecTypeH264, AVVideoWidthKey: @1920, AVVideoHeightKey: @1080, AVVideoCompressionPropertiesKey: @{AVVideoAverageBitRateKey: @8000000}}];
  AVAssetWriterInputPixelBufferAdaptor *px = [AVAssetWriterInputPixelBufferAdaptor assetWriterInputPixelBufferAdaptorWithAssetWriterInput:v sourcePixelBufferAttributes:@{(id)kCVPixelBufferPixelFormatTypeKey: @(kCVPixelFormatType_32BGRA), (id)kCVPixelBufferWidthKey: @1920, (id)kCVPixelBufferHeightKey: @1080}];
  AVAssetWriterInput *s = [AVAssetWriterInput assetWriterInputWithMediaType:AVMediaTypeAudio outputSettings:@{AVFormatIDKey: @(kAudioFormatMPEG4AAC), AVSampleRateKey: @44100, AVNumberOfChannelsKey: @1, AVEncoderBitRateKey: @128000}];
  [w addInput:v]; [w addInput:s];
  AVURLAsset *as = [AVURLAsset URLAssetWithURL:[NSURL fileURLWithPath:@(argv[3])] options:nil]; AVAssetReader *rd = [AVAssetReader assetReaderWithAsset:as error:&err];
#pragma clang diagnostic ignored "-Wdeprecated-declarations"
  AVAssetReaderTrackOutput *ro = [AVAssetReaderTrackOutput assetReaderTrackOutputWithTrack:[as tracksWithMediaType:AVMediaTypeAudio][0] outputSettings:@{AVFormatIDKey: @(kAudioFormatLinearPCM), AVLinearPCMBitDepthKey: @16, AVLinearPCMIsFloatKey: @NO, AVLinearPCMIsBigEndianKey: @NO, AVLinearPCMIsNonInterleaved: @NO}];
  [rd addOutput:ro]; [rd startReading]; [w startWriting]; [w startSessionAtSourceTime:kCMTimeZero];
  NSUInteger n = 0; BOOL audio = YES; CGColorSpaceRef cs = CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
  while ((n < files.count || audio) && w.status == AVAssetWriterStatusWriting) { @autoreleasepool { BOOL idle = YES;
    if (n < files.count && v.readyForMoreMediaData) { idle = NO;
      CGImageSourceRef src = CGImageSourceCreateWithURL((__bridge CFURLRef)[NSURL fileURLWithPath:[dir stringByAppendingPathComponent:files[n]]], NULL); CGImageRef im = CGImageSourceCreateImageAtIndex(src, 0, NULL);
      CVPixelBufferRef b = NULL; CVPixelBufferPoolCreatePixelBuffer(NULL, px.pixelBufferPool, &b); CVPixelBufferLockBaseAddress(b, 0);
      CGContextRef c = CGBitmapContextCreate(CVPixelBufferGetBaseAddress(b), 1920, 1080, 8, CVPixelBufferGetBytesPerRow(b), cs, kCGImageAlphaNoneSkipFirst | kCGBitmapByteOrder32Little);
      CGContextDrawImage(c, CGRectMake(0, 0, 1920, 1080), im); CGContextRelease(c); CVPixelBufferUnlockBaseAddress(b, 0);
      [px appendPixelBuffer:b withPresentationTime:CMTimeMake(n, fps)]; CVPixelBufferRelease(b); CGImageRelease(im); CFRelease(src); if (++n == files.count) [v markAsFinished]; }
    if (audio && s.readyForMoreMediaData) { idle = NO; CMSampleBufferRef b = [ro copyNextSampleBuffer]; if (b) { [s appendSampleBuffer:b]; CFRelease(b); } else { [s markAsFinished]; audio = NO; } }
    if (idle) usleep(2000); } }
  dispatch_semaphore_t done = dispatch_semaphore_create(0); [w finishWritingWithCompletionHandler:^{ dispatch_semaphore_signal(done); }]; dispatch_semaphore_wait(done, DISPATCH_TIME_FOREVER);
  if (w.status != AVAssetWriterStatusCompleted) { fprintf(stderr, "FAILED: %s\n", w.error.description.UTF8String); return 1; }
  AVURLAsset *r = [AVURLAsset URLAssetWithURL:[NSURL fileURLWithPath:out] options:nil]; AVAssetImageGenerator *gen = [AVAssetImageGenerator assetImageGeneratorWithAsset:r]; gen.requestedTimeToleranceBefore = gen.requestedTimeToleranceAfter = kCMTimeZero;
  printf("wrote %s: %lu frames, %.1f s, %lu video and %lu audio track\n", argv[4], (unsigned long)n, CMTimeGetSeconds(r.duration), [r tracksWithMediaType:AVMediaTypeVideo].count, [r tracksWithMediaType:AVMediaTypeAudio].count);
  for (int i = 5; i < argc; i++) { CGImageRef im = [gen copyCGImageAtTime:CMTimeMakeWithSeconds(atof(argv[i]), 600) actualTime:NULL error:nil]; NSString *p = [NSString stringWithFormat:@"%@.check%02d.jpg", out, i - 4]; CGImageDestinationRef d = CGImageDestinationCreateWithURL((__bridge CFURLRef)[NSURL fileURLWithPath:p], CFSTR("public.jpeg"), 1, NULL); CGImageDestinationAddImage(d, im, NULL); CGImageDestinationFinalize(d); }
} return 0; }
