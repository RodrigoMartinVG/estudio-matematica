// heads: print the first two non-empty text lines of every page as JSON [[page, "line1 | line2"], ...]
import Foundation
import PDFKit
let a = CommandLine.arguments
guard a.count >= 3, let doc = PDFDocument(url: URL(fileURLWithPath: a[1])) else { print("usage: heads <pdf> <out.json>"); exit(2) }
var out: [[String]] = []
for i in 0..<doc.pageCount {
    let t = doc.page(at: i)?.string ?? ""
    let ls = t.split(whereSeparator: \.isNewline).map { $0.trimmingCharacters(in: .whitespaces) }.filter { !$0.isEmpty }
    out.append([String(i), ls.prefix(2).joined(separator: " | ").prefix(140).description])
}
try! JSONSerialization.data(withJSONObject: out, options: [.prettyPrinted]).write(to: URL(fileURLWithPath: a[2]))
print("pages \(doc.pageCount)")
