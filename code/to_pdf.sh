#!/bin/zsh
# Convert .docx files to PDF with Microsoft Word (macOS). Usage: code/to_pdf.sh file1.docx [file2.docx ...]
# Word is sandboxed, so files are copied into its container folder, converted there and moved back.
C="$HOME/Library/Containers/com.microsoft.Word/Data/tmp_export"
mkdir -p "$C"
for f in "$@"; do
  src="$(cd "$(dirname "$f")" && pwd)/$(basename "$f")"
  base="$(basename "$f" .docx)"
  cp "$src" "$C/$base.docx"
  osascript <<EOF
tell application "Microsoft Word"
  open POSIX file "$C/$base.docx"
  delay 4
  set theDoc to document 1
  save as theDoc file name "$C/$base.pdf" file format format PDF
  close theDoc saving no
end tell
EOF
  mv "$C/$base.pdf" "$(dirname "$src")/$base.pdf" && echo "pdf: $(dirname "$src")/$base.pdf"
done
rm -rf "$C"
