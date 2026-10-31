// Subject cutout with macOS Vision (VNGenerateForegroundInstanceMaskRequest): transparent PNG of every foreground instance.
// usage: swift src/tools/cutout.swift <in.jpg|png> <out.png> [x y w h]   (optional crop in source pixels first,
//        so Vision doesn't keep background blobs; then trim the result to its alpha bounding box)
import AppKit
import CoreImage
import Vision

let a = CommandLine.arguments
guard a.count >= 3, var img = CIImage(contentsOf: URL(fileURLWithPath: a[1])) else { fatalError("usage: cutout.swift in out [x y w h]") }
if a.count == 7, let x = Double(a[3]), let y = Double(a[4]), let w = Double(a[5]), let h = Double(a[6]) {
    // CIImage origin is bottom-left; the crop is given top-left like every other tool
    img = img.cropped(to: CGRect(x: x, y: img.extent.height - y - h, width: w, height: h))
    img = img.transformed(by: CGAffineTransform(translationX: -img.extent.minX, y: -img.extent.minY))
}
let req = VNGenerateForegroundInstanceMaskRequest()
let handler = VNImageRequestHandler(ciImage: img)
try handler.perform([req])
guard let r = req.results?.first else { fatalError("no subject found") }
let buf = try r.generateMaskedImage(ofInstances: r.allInstances, from: handler, croppedToInstancesExtent: true)
let ctx = CIContext()
let out = CIImage(cvPixelBuffer: buf)
try ctx.writePNGRepresentation(of: out, to: URL(fileURLWithPath: a[2]), format: .RGBA8, colorSpace: CGColorSpace(name: CGColorSpace.sRGB)!)
print("\(a[2]): \(Int(out.extent.width))x\(Int(out.extent.height))")
