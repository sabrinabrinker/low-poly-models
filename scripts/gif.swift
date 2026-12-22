// Join numbered PNG frames (0000.png, 0001.png, ...) into a looping 30 fps GIF.
//   swift scripts/gif.swift <frames folder> <out.gif> [longest side in pixels]
// macOS only; needs no extra tools. GIF time runs in 1/100 s, so frames last
// 3, 3 and 4 hundredths in turn: exactly 30 a second.
import Foundation
import ImageIO
import UniformTypeIdentifiers

let args = CommandLine.arguments
let files = try! FileManager.default.contentsOfDirectory(atPath: args[1]).filter { $0.hasSuffix(".png") }.sorted()
let side = args.count > 3 ? Int(args[3])! : 720
let dest = CGImageDestinationCreateWithURL(URL(fileURLWithPath: args[2]) as CFURL, UTType.gif.identifier as CFString, files.count, nil)!
CGImageDestinationSetProperties(dest, [kCGImagePropertyGIFDictionary: [kCGImagePropertyGIFLoopCount: 0]] as CFDictionary)
for (i, name) in files.enumerated() {
    let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: args[1] + "/" + name) as CFURL, nil)!
    let small = [kCGImageSourceCreateThumbnailFromImageAlways: true, kCGImageSourceThumbnailMaxPixelSize: side] as CFDictionary
    let wait = i % 3 == 2 ? 0.04 : 0.03
    CGImageDestinationAddImage(dest, CGImageSourceCreateThumbnailAtIndex(src, 0, small)!,
        [kCGImagePropertyGIFDictionary: [kCGImagePropertyGIFDelayTime: wait, kCGImagePropertyGIFUnclampedDelayTime: wait]] as CFDictionary)
}
print(CGImageDestinationFinalize(dest) ? "saved \(files.count) frames" : "failed")
