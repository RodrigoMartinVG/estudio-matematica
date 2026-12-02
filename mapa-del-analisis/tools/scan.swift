// scan: per-page rigor markers + printed page numbers, plus full text of the last pages (alphabetical index).
// usage: scan <pdf> <out.json>
// pages[i] = [chars, theorems, proofs, definitions, firstNumericToken, lastNumericToken]
import Foundation
import PDFKit

let a = CommandLine.arguments
guard a.count >= 3 else { print("usage: scan <pdf> <out.json>"); exit(2) }
guard let doc = PDFDocument(url: URL(fileURLWithPath: a[1])) else {
    try! "{\"n\":0,\"pages\":[],\"tail\":[]}".write(toFile: a[2], atomically: true, encoding: .utf8); print("cannot open"); exit(0)
}
func rx(_ p: String) -> NSRegularExpression { try! NSRegularExpression(pattern: p, options: [.caseInsensitive, .anchorsMatchLines]) }
let thm = rx("^\\s*(\\d+(\\.\\d+)*\\.?\\s+)?(theorem|teorema|lemma|lema|proposition|proposici[oó]n|corollary|corolario)\\b[\\s\\d.:(]")
let prf = rx("^\\s*(proof|demostraci[oó]n|dem\\.|prueba)\\b[\\s.:]")
let dfn = rx("^\\s*(\\d+(\\.\\d+)*\\.?\\s+)?(definition|definici[oó]n)\\b[\\s\\d.:(]")
let num = try! NSRegularExpression(pattern: "^\\s*(\\d{1,4})\\s*$|^\\s*(\\d{1,4})\\s+\\S|\\S\\s+(\\d{1,4})\\s*$", options: [])
func count(_ r: NSRegularExpression, _ s: String) -> Int { r.numberOfMatches(in: s, range: NSRange(s.startIndex..., in: s)) }
func pnum(_ line: String) -> Int {
    let ns = line as NSString
    guard let m = num.firstMatch(in: line, range: NSRange(location: 0, length: ns.length)) else { return -1 }
    for g in 1...3 { let r = m.range(at: g); if r.location != NSNotFound { return Int(ns.substring(with: r)) ?? -1 } }
    return -1
}
var pages: [[Int]] = []
let n = doc.pageCount
let tailFrom = max(0, n - max(30, n / 9))
var tail: [[String: Any]] = []
for i in 0..<n {
    autoreleasepool {
        let t = doc.page(at: i)?.string ?? ""
        let lines = t.split(whereSeparator: \.isNewline).map(String.init).filter { !$0.trimmingCharacters(in: .whitespaces).isEmpty }
        let f = lines.first.map { pnum(String($0.prefix(80))) } ?? -1
        let l = lines.last.map { pnum(String($0.suffix(80))) } ?? -1
        pages.append([t.count, count(thm, t), count(prf, t), count(dfn, t), f, l])
        if i >= tailFrom { tail.append(["page": i, "text": String(t.prefix(9000))]) }
    }
}
let obj: [String: Any] = ["n": n, "pages": pages, "tail": tail]
try! JSONSerialization.data(withJSONObject: obj).write(to: URL(fileURLWithPath: a[2]))
let tot = pages.reduce(0) { $0 + $1[1] + $1[2] }
print("\(n)p markers=\(tot) chars=\(pages.reduce(0) { $0 + $1[0] })")
