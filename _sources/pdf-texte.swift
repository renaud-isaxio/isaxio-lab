import PDFKit
for p in CommandLine.arguments.dropFirst() { if let d = PDFDocument(url: URL(fileURLWithPath: p)) { print("=== \(p)\n\(d.string ?? "")") } }
