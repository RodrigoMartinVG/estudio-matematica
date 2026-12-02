// pagetext: dump the text of every page as JSON [ "page0 text", ... ]
import Foundation
import PDFKit
let a = CommandLine.arguments
guard a.count >= 3, let doc = PDFDocument(url: URL(fileURLWithPath: a[1])) else { exit(2) }
var out: [String] = []
for i in 0..<doc.pageCount { autoreleasepool { out.append(doc.page(at: i)?.string ?? "") } }
try! JSONSerialization.data(withJSONObject: out).write(to: URL(fileURLWithPath: a[2]))
print(doc.pageCount)
