// Render pages of a PDF to PNG for visual checking: swift code/pdfpages.swift file.pdf outdir [first] [last]
import AppKit
import PDFKit

let args = CommandLine.arguments
guard args.count >= 3, let doc = PDFDocument(url: URL(fileURLWithPath: args[1])) else {
    print("usage: pdfpages.swift file.pdf outdir [first] [last]"); exit(1)
}
let first = args.count > 3 ? Int(args[3])! : 1
let last = args.count > 4 ? Int(args[4])! : doc.pageCount
try? FileManager.default.createDirectory(atPath: args[2], withIntermediateDirectories: true)
for i in first...min(last, doc.pageCount) {
    guard let page = doc.page(at: i - 1) else { continue }
    let img = page.thumbnail(of: NSSize(width: 850, height: 1100), for: .mediaBox)
    if let tiff = img.tiffRepresentation, let rep = NSBitmapImageRep(data: tiff),
       let png = rep.representation(using: .png, properties: [:]) {
        try? png.write(to: URL(fileURLWithPath: "\(args[2])/p\(i).png"))
    }
}
print("pages:", doc.pageCount)
