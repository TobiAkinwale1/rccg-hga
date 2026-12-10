import AppKit
// usage: fav.swift <src> <outdir>
let a = CommandLine.arguments
guard let img = NSImage(contentsOfFile: a[1]), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { fatalError("load") }
let crops: [String: (CGRect, CGFloat)] = [
  "wings":  (CGRect(x: 370, y: 722, width: 815, height: 365), 0.08),
  "shield": (CGRect(x: 628, y: 722, width: 300, height: 360), 0.10),
]
for (name, (r, pad)) in crops {
  guard let part = cg.cropping(to: r) else { continue }
  for size in [32, 180, 512] {
    let s = CGFloat(size)
    let ctx = CGContext(data: nil, width: size, height: size, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.interpolationQuality = .high
    ctx.setFillColor(CGColor(red: 0, green: 0, blue: 0, alpha: 1))
    ctx.addPath(CGPath(roundedRect: CGRect(x: 0, y: 0, width: s, height: s), cornerWidth: s * 0.18, cornerHeight: s * 0.18, transform: nil))
    ctx.fillPath()
    let avail = s * (1 - 2 * pad)
    let k = min(avail / r.width, avail / r.height)
    let w = r.width * k, h = r.height * k
    ctx.draw(part, in: CGRect(x: (s - w) / 2, y: (s - h) / 2, width: w, height: h))
    let rep = NSBitmapImageRep(cgImage: ctx.makeImage()!)
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "\(a[2])/\(name)-\(size).png"))
  }
}
