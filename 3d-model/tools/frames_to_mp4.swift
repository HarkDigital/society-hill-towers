// Round 279 (the phone plan's F3): a folder of same-sized frames (JPEG or PNG, taken in name order) to an H.264 MP4 with
// AVFoundation, and a JPEG poster of the video's first frame. This Mac has no ffmpeg and the pipeline downloads nothing:
// AVAssetWriter is macOS's own encoder (VideoToolbox). bake_landing.py compiles this once (swiftc -O) and runs it on the
// flyover's frames; the capture skill's scripts/frames_to_mp4.swift is the quick one for a probe's frames.
//
// usage: frames_to_mp4 <frames dir> <out.mp4> [--fps 30] [--size 720x1280] [--kbps 800] [--keyint 150] [--loop 30]
//                      [--poster <out.jpg>] [--poster-quality 0.7]
//   --size   scales every frame to that size (a frame drawn at 1.5 times is taken down with CoreGraphics' high quality
//            filter, which is the supersampling); the default is the frames' own size
//   --kbps   the H.264 stream's average bit rate (High profile, CABAC, B-frames); the file lands near it, not on it
//   --loop n the frames carry n more than the video: the first n frames of the video are the last n laid over the first n,
//            from all the last to all the first, so the video's end runs on into its start with no cut when it loops
//   --poster the video's first frame (after the loop's blend), at --size, for the page's <video poster>
// The file is written for the web: the index (moov) first, so a browser starts playing before the whole file is in.
// Prints one line of JSON: frames, seconds, size, bytes, the poster's bytes.
import AVFoundation
import CoreGraphics
import Foundation
import ImageIO

func fail(_ s: String) -> Never { FileHandle.standardError.write((s + "\n").data(using: .utf8)!); exit(2) }
var a = Array(CommandLine.arguments.dropFirst())
func opt(_ k: String) -> String? { if let i = a.firstIndex(of: "--" + k), i + 1 < a.count { let v = a[i + 1]; a.removeSubrange(i...(i + 1)); return v }; return nil }
let fps = Int32(opt("fps") ?? "30") ?? 30, kbps = Int(opt("kbps") ?? "800") ?? 800, keyint = Int(opt("keyint") ?? "150") ?? 150
let loopN = Int(opt("loop") ?? "0") ?? 0, posterPath = opt("poster"), posterQ = Double(opt("poster-quality") ?? "0.7") ?? 0.7
let sizeArg = opt("size")
guard a.count == 2 else { fail("usage: frames_to_mp4 <frames dir> <out.mp4> [--fps 30] [--size WxH] [--kbps 800] [--keyint 150] [--loop n] [--poster out.jpg] [--poster-quality 0.7]") }
let dir = a[0], out = URL(fileURLWithPath: a[1])
let files = ((try? FileManager.default.contentsOfDirectory(atPath: dir)) ?? [])
  .filter { $0.lowercased().hasSuffix(".jpg") || $0.lowercased().hasSuffix(".jpeg") || $0.lowercased().hasSuffix(".png") }.sorted()
guard files.count > loopN * 2, files.count - loopN >= 2 else { fail("frames_to_mp4: \(files.count) frames in \(dir), not enough for a loop of \(loopN)") }

func load(_ i: Int) -> CGImage {
  let u = URL(fileURLWithPath: dir).appendingPathComponent(files[i])
  guard let src = CGImageSourceCreateWithURL(u as CFURL, nil), let im = CGImageSourceCreateImageAtIndex(src, 0, nil) else { fail("frames_to_mp4: cannot read \(u.path)") }
  return im
}
let first = load(0)
var W = first.width, H = first.height
if let s = sizeArg {
  let p = s.split(separator: "x").compactMap { Int($0) }
  guard p.count == 2, p[0] > 0, p[1] > 0 else { fail("--size takes WxH, not \(s)") }
  W = p[0]; H = p[1]
}
guard W % 2 == 0 && H % 2 == 0 else { fail("frames_to_mp4: H.264 wants an even size, not \(W)x\(H)") }

// one frame of the video, composed in its own context (the poster is made from the same pixels)
let sRGB = CGColorSpace(name: CGColorSpace.sRGB)!
let info = CGImageAlphaInfo.noneSkipFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue   // BGRA in memory, as the pixel buffer
guard let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: W * 4, space: sRGB, bitmapInfo: info) else { fail("frames_to_mp4: no context") }
ctx.interpolationQuality = .high
let rect = CGRect(x: 0, y: 0, width: W, height: H)
let L = files.count - loopN   // the video's frames
func compose(_ i: Int) {
  ctx.setAlpha(1)
  if i < loopN {   // the loop's blend: the frame after the video's last, fading out over the first ones
    ctx.draw(load(L + i), in: rect)
    ctx.setAlpha(CGFloat(i) / CGFloat(loopN))
    ctx.draw(load(i), in: rect)
    ctx.setAlpha(1)
  } else {
    ctx.draw(load(i), in: rect)
  }
}

try? FileManager.default.removeItem(at: out)
guard let w = try? AVAssetWriter(outputURL: out, fileType: .mp4) else { fail("frames_to_mp4: cannot write \(out.path)") }
w.shouldOptimizeForNetworkUse = true   // the moov atom first: a browser can start before the file is all in
let input = AVAssetWriterInput(mediaType: .video, outputSettings: [
  AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: W, AVVideoHeightKey: H,
  AVVideoColorPropertiesKey: [AVVideoColorPrimariesKey: AVVideoColorPrimaries_ITU_R_709_2, AVVideoTransferFunctionKey: AVVideoTransferFunction_ITU_R_709_2, AVVideoYCbCrMatrixKey: AVVideoYCbCrMatrix_ITU_R_709_2],
  AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: kbps * 1000, AVVideoMaxKeyFrameIntervalKey: keyint, AVVideoExpectedSourceFrameRateKey: Int(fps),
                                    AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel, AVVideoH264EntropyModeKey: AVVideoH264EntropyModeCABAC,
                                    AVVideoAllowFrameReorderingKey: true]])
input.expectsMediaDataInRealTime = false
let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: input, sourcePixelBufferAttributes: [
  kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA, kCVPixelBufferWidthKey as String: W, kCVPixelBufferHeightKey as String: H])
w.add(input)
guard w.startWriting() else { fail("frames_to_mp4: \(w.error?.localizedDescription ?? "the writer would not start")") }
w.startSession(atSourceTime: .zero)
var posterBytes = 0
for i in 0..<L {
  compose(i)
  if i == 0, let p = posterPath, let im = ctx.makeImage() {
    let u = URL(fileURLWithPath: p)
    guard let d = CGImageDestinationCreateWithURL(u as CFURL, "public.jpeg" as CFString, 1, nil) else { fail("frames_to_mp4: cannot write \(p)") }
    CGImageDestinationAddImage(d, im, [kCGImageDestinationLossyCompressionQuality: posterQ] as CFDictionary)
    guard CGImageDestinationFinalize(d) else { fail("frames_to_mp4: the poster did not write") }
    posterBytes = (try? FileManager.default.attributesOfItem(atPath: p)[.size] as? Int) ?? 0
  }
  var pb: CVPixelBuffer? = nil
  guard let pool = adaptor.pixelBufferPool, CVPixelBufferPoolCreatePixelBuffer(nil, pool, &pb) == kCVReturnSuccess, let buf = pb else { fail("frames_to_mp4: no pixel buffer at frame \(i)") }
  CVPixelBufferLockBaseAddress(buf, [])
  let dst = CVPixelBufferGetBaseAddress(buf)!, dstRow = CVPixelBufferGetBytesPerRow(buf), src = ctx.data!
  for y in 0..<H { memcpy(dst + y * dstRow, src + y * W * 4, W * 4) }
  CVPixelBufferUnlockBaseAddress(buf, [])
  while !input.isReadyForMoreMediaData { usleep(2000) }
  guard adaptor.append(buf, withPresentationTime: CMTime(value: CMTimeValue(i), timescale: fps)) else { fail("frames_to_mp4: frame \(i) was refused: \(w.error?.localizedDescription ?? "")") }
}
input.markAsFinished()
let done = DispatchSemaphore(value: 0)
w.finishWriting { done.signal() }
done.wait()
guard w.status == .completed else { fail("frames_to_mp4: \(w.error?.localizedDescription ?? "the writer did not finish")") }
let bytes = (try? FileManager.default.attributesOfItem(atPath: out.path)[.size] as? Int) ?? 0
print("{\"frames\": \(L), \"seconds\": \(Double(L) / Double(fps)), \"w\": \(W), \"h\": \(H), \"kbps\": \(kbps), \"bytes\": \(bytes), \"poster\": \(posterBytes)}")
