// tocx: extract outline (bookmarks) and front/back page text from a PDF; optional OCR of pages.
// usage: tocx <pdf> <out.json> [ocr <firstPage> <lastPage>]
import Foundation
import PDFKit
import Vision
import AppKit

struct Entry: Codable { let level: Int; let title: String; let page: Int }
struct PageText: Codable { let page: Int; let text: String }
struct Result: Codable {
    var pageCount: Int
    var outline: [Entry]
    var textPages: [PageText]
    var textChars: Int
    var ocrPages: [PageText]
    var error: String?
}

// Bookmark titles can come padded with NULs (Rosenthal, tom Dieck) or broken into lines with \r (Artin, Kreyszig):
// drop the NULs, turn every other control character, with the spaces around it, into one space, and trim.
func cleanTitle(_ s: String) -> String {
    var out = String.UnicodeScalarView()
    var gap = false  // a control character was just dropped: one space before the next visible character
    for u in s.unicodeScalars {
        if u.value == 0 { continue }
        if u.properties.generalCategory == .control {
            while let last = out.last, last == " " { out.removeLast() }
            gap = true
        } else if gap && u == " " {
            continue
        } else {
            if gap { out.append(" "); gap = false }
            out.append(u)
        }
    }
    return String(out).trimmingCharacters(in: .whitespacesAndNewlines)
}

func walk(_ node: PDFOutline, _ level: Int, _ doc: PDFDocument, _ out: inout [Entry]) {
    for i in 0..<node.numberOfChildren {
        guard let c = node.child(at: i) else { continue }
        var p = -1
        if let d = c.destination, let pg = d.page { p = doc.index(for: pg) }
        else if let a = c.action as? PDFActionGoTo, let pg = a.destination.page { p = doc.index(for: pg) }
        out.append(Entry(level: level, title: cleanTitle(c.label ?? ""), page: p))
        walk(c, level + 1, doc, &out)
    }
}

func ocr(_ page: PDFPage) -> String {
    let bounds = page.bounds(for: .mediaBox)
    let scale: CGFloat = 2.0
    let w = Int(bounds.width * scale), h = Int(bounds.height * scale)
    guard w > 0, h > 0,
          let ctx = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0,
                              space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else { return "" }
    ctx.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1))
    ctx.fill(CGRect(x: 0, y: 0, width: w, height: h))
    ctx.scaleBy(x: scale, y: scale)
    page.draw(with: .mediaBox, to: ctx)
    guard let img = ctx.makeImage() else { return "" }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.recognitionLanguages = ["es-ES", "en-US"]
    req.usesLanguageCorrection = true
    let handler = VNImageRequestHandler(cgImage: img, options: [:])
    try? handler.perform([req])
    let lines = (req.results ?? []).compactMap { $0.topCandidates(1).first?.string }
    return lines.joined(separator: "\n")
}

let args = CommandLine.arguments
guard args.count >= 3 else { print("usage: tocx <pdf> <out.json> [ocr a b]"); exit(2) }
let url = URL(fileURLWithPath: args[1])
var res = Result(pageCount: 0, outline: [], textPages: [], textChars: 0, ocrPages: [], error: nil)
if let doc = PDFDocument(url: url) {
    res.pageCount = doc.pageCount
    if let root = doc.outlineRoot { walk(root, 0, doc, &res.outline) }
    if args.count >= 6 && args[3] == "ocr" {
        let a = max(0, Int(args[4]) ?? 0), b = min(doc.pageCount - 1, Int(args[5]) ?? 0)
        if a <= b { for i in a...b { if let pg = doc.page(at: i) { res.ocrPages.append(PageText(page: i, text: ocr(pg))) } } }
    } else {
        // front 45 pages + last 25 pages of embedded text
        var idx: [Int] = Array(0..<min(45, doc.pageCount))
        if doc.pageCount > 45 { idx += Array(max(45, doc.pageCount - 25)..<doc.pageCount) }
        for i in idx {
            let t = doc.page(at: i)?.string ?? ""
            res.textChars += t.count
            res.textPages.append(PageText(page: i, text: String(t.prefix(6000))))
        }
    }
} else { res.error = "cannot open" }
let enc = JSONEncoder(); enc.outputFormatting = [.prettyPrinted]
try! enc.encode(res).write(to: URL(fileURLWithPath: args[2]))
print("\(res.pageCount)p outline=\(res.outline.count) chars=\(res.textChars) ocr=\(res.ocrPages.count) \(res.error ?? "")")
