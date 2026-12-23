// Render regions of PDF pages to trimmed PNG files (macOS PDFKit).
// usage: pdfcrop <book.pdf> <tasks.json> <scale>
// tasks.json: [{"page":32,"out":"/path/fig-1-1.png","x0":0,"y0":240,"x1":531,"y1":520}, ...]  (PDF points, origin bottom-left)
// prints one line per task: "<out> <width> <height>" or "<out> FAIL"
import Foundation
import PDFKit
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers

let args = CommandLine.arguments
guard args.count >= 4, let doc = PDFDocument(url: URL(fileURLWithPath: args[1])) else { print("cannot open pdf"); exit(1) }
let scale = CGFloat(Double(args[3]) ?? 3.0)
let data = try! Data(contentsOf: URL(fileURLWithPath: args[2]))
let tasks = try! JSONSerialization.jsonObject(with: data) as! [[String: Any]]

func num(_ v: Any?) -> CGFloat { CGFloat((v as? NSNumber)?.doubleValue ?? 0) }

for t in tasks {
    let out = t["out"] as! String
    guard let page = doc.page(at: (t["page"] as! NSNumber).intValue) else { print("\(out) FAIL"); continue }
    let x0 = num(t["x0"]), y0 = num(t["y0"]), x1 = num(t["x1"]), y1 = num(t["y1"])
    let w = Int(((x1 - x0) * scale).rounded(.up)), h = Int(((y1 - y0) * scale).rounded(.up))
    if w < 10 || h < 10 { print("\(out) FAIL"); continue }
    let cs = CGColorSpaceCreateDeviceRGB()
    guard let ctx = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4, space: cs,
                              bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { print("\(out) FAIL"); continue }
    ctx.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1))
    ctx.fill(CGRect(x: 0, y: 0, width: w, height: h))
    ctx.scaleBy(x: scale, y: scale)
    ctx.translateBy(x: -x0, y: -y0)
    page.draw(with: .mediaBox, to: ctx)
    guard let px = ctx.data else { print("\(out) FAIL"); continue }
    let buf = px.bindMemory(to: UInt8.self, capacity: w * h * 4)
    var minX = w, minY = h, maxX = -1, maxY = -1
    for y in 0..<h {
        let row = y * w * 4
        for x in 0..<w {
            let i = row + x * 4
            if buf[i] < 240 || buf[i + 1] < 240 || buf[i + 2] < 240 {
                if x < minX { minX = x }; if x > maxX { maxX = x }
                if y < minY { minY = y }; if y > maxY { maxY = y }
            }
        }
    }
    if maxX < 0 { print("\(out) EMPTY"); continue }
    let pad = Int(6 * scale / 3)
    let cx = max(0, minX - pad), cy = max(0, minY - pad)
    let cw = min(w, maxX + pad + 1) - cx, ch = min(h, maxY + pad + 1) - cy
    guard let full = ctx.makeImage(), let img = full.cropping(to: CGRect(x: cx, y: cy, width: cw, height: ch)),
          let dest = CGImageDestinationCreateWithURL(URL(fileURLWithPath: out) as CFURL, UTType.png.identifier as CFString, 1, nil)
    else { print("\(out) FAIL"); continue }
    CGImageDestinationAddImage(dest, img, nil)
    CGImageDestinationFinalize(dest)
    print("\(out) \(cw) \(ch)")
}
