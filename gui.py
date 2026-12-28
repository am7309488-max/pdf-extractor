"""Elegant Tkinter GUI for pdf-extractor.

Run it with: python gui.py
Or open this file in IDLE and press F5.
"""

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, simpledialog, ttk

import pymupdf

from pdf_extractor import extract_images, extract_text
from pdf_extractor.extractor import pages_to_text
from pdf_extractor.layout import extract_layout_html
from pdf_extractor.mistral_ocr import save_mistral_ocr_output
from pdf_extractor.ocr import ocr_pdf
from pdf_extractor.ocr_layout import extract_ocr_layout_html
from pdf_extractor.render import render_page_png
from pdf_extractor.word_export import extract_word_docx

BG = "#f3f4f6"
CARD = "#ffffff"
TEXT = "#1f2937"
MUTED = "#6b7280"


class PDFExtractorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PDF Extractor")
        self.geometry("740x560")
        self.minsize(640, 480)
        self.pdf_path = None
        self._setup_style()
        self._build_ui()

    def _setup_style(self):
        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        self.configure(bg=BG)
        style.configure("TFrame", background=BG)
        style.configure("Card.TFrame", background=CARD)
        style.configure("TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 10))
        style.configure("Muted.TLabel", background=BG, foreground=MUTED, font=("Segoe UI", 9))
        style.configure(
            "Title.TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 22, "bold")
        )
        style.configure("Card.TLabel", background=CARD, foreground=TEXT, font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10))
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))

    def _build_ui(self):
        header = ttk.Frame(self)
        header.pack(fill="x", padx=24, pady=(20, 8))
        ttk.Label(header, text="PDF Extractor", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header, text="Extract text and images from your PDF files", style="Muted.TLabel"
        ).pack(anchor="w")

        card = ttk.Frame(self, style="Card.TFrame", padding=16)
        card.pack(fill="x", padx=24, pady=8)
        ttk.Label(card, text="1. Choose a PDF file", style="Card.TLabel").pack(anchor="w")
        row = ttk.Frame(card, style="Card.TFrame")
        row.pack(fill="x", pady=(8, 0))
        ttk.Button(row, text="Browse...", command=self.browse_pdf).pack(side="left")
        self.file_label = ttk.Label(row, text="No file selected", style="Card.TLabel")
        self.file_label.pack(side="left", padx=10)

        ttk.Label(card, text="2. Choose an action", style="Card.TLabel").pack(
            anchor="w", pady=(14, 0)
        )
        actions = ttk.Frame(card, style="Card.TFrame")
        actions.pack(fill="x", pady=(8, 0))
        ttk.Button(actions, text="PDF Info", command=self.show_info).pack(
            side="left", padx=(0, 8)
        )
        ttk.Button(
            actions, text="Extract Text", style="Accent.TButton", command=self.extract_text_action
        ).pack(side="left", padx=4)
        ttk.Button(
            actions,
            text="Extract Images",
            style="Accent.TButton",
            command=self.extract_images_action,
        ).pack(side="left", padx=4)
        ttk.Button(
            actions,
            text="Layout HTML",
            style="Accent.TButton",
            command=self.layout_html_action,
        ).pack(side="left", padx=4)
        ttk.Button(
            actions,
            text="Save Page PNG",
            style="Accent.TButton",
            command=self.save_page_png_action,
        ).pack(side="left", padx=4)

        actions2 = ttk.Frame(card, style="Card.TFrame")
        actions2.pack(fill="x", pady=(8, 0))
        ttk.Button(
            actions2,
            text="Mistral OCR (AI)",
            style="Accent.TButton",
            command=self.mistral_ocr_action,
        ).pack(side="left", padx=4)
        ttk.Button(
            actions2,
            text="OCR (Tesseract, free)",
            style="Accent.TButton",
            command=self.tesseract_ocr_action,
        ).pack(side="left", padx=4)
        ttk.Button(
            actions2,
            text="Text + Image HTML",
            style="Accent.TButton",
            command=self.ocr_layout_html_action,
        ).pack(side="left", padx=4)

        actions3 = ttk.Frame(card, style="Card.TFrame")
        actions3.pack(fill="x", pady=(8, 0))
        ttk.Button(
            actions3,
            text="Word (.docx)",
            style="Accent.TButton",
            command=self.word_export_action,
        ).pack(side="left", padx=4)

        ttk.Label(self, text="Output", style="TLabel").pack(anchor="w", padx=24, pady=(12, 4))
        self.output = scrolledtext.ScrolledText(
            self,
            wrap="word",
            font=("Segoe UI", 10),
            bg=CARD,
            fg=TEXT,
            relief="flat",
            borderwidth=1,
            padx=10,
            pady=10,
        )
        self.output.pack(fill="both", expand=True, padx=24, pady=(0, 8))

        self.status = ttk.Label(self, text="Ready", style="Muted.TLabel")
        self.status.pack(anchor="w", padx=24, pady=(0, 14))

    def _require_pdf(self):
        if self.pdf_path is None:
            messagebox.showwarning("No PDF", "Please choose a PDF file first.")
            return False
        return True

    def _set_output(self, content):
        self.output.delete("1.0", "end")
        self.output.insert("1.0", content)

    def browse_pdf(self):
        path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
        if not path:
            return
        self.pdf_path = path
        self.file_label.config(text=path)
        self.status.config(text=f"Selected: {path}")

    def show_info(self):
        if not self._require_pdf():
            return
        try:
            with pymupdf.open(self.pdf_path) as doc:
                lines = [f"Pages: {doc.page_count}", ""]
                for key, value in doc.metadata.items():
                    if value:
                        lines.append(f"{key}: {value}")
                self._set_output("\n".join(lines))
            self.status.config(text="Info loaded")
        except Exception as exc:
            messagebox.showerror("Error", f"Could not read the PDF:\n{exc}")

    def extract_text_action(self):
        if not self._require_pdf():
            return
        target = filedialog.asksaveasfilename(
            defaultextension=".txt", filetypes=[("Text files", "*.txt")]
        )
        if not target:
            return
        try:
            content = pages_to_text(extract_text(self.pdf_path))
            with open(target, "w", encoding="utf-8") as handle:
                handle.write(content)
            self._set_output(content)
            self.status.config(text=f"Text saved to {target}")
        except Exception as exc:
            messagebox.showerror("Error", f"Text extraction failed:\n{exc}")

    def extract_images_action(self):
        if not self._require_pdf():
            return
        folder = filedialog.askdirectory()
        if not folder:
            return
        try:
            results = extract_images(self.pdf_path, folder)
            listing = "\n".join(
                f"Page {item.page} | {item.width}x{item.height} | {item.ext} | "
                f"{item.size_bytes} bytes"
                for item in results
            )
            self._set_output(listing or "No images found in this PDF.")
            self.status.config(text=f"Extracted {len(results)} image(s) to {folder}")
        except Exception as exc:
            messagebox.showerror("Error", f"Image extraction failed:\n{exc}")

    def layout_html_action(self):
        if not self._require_pdf():
            return
        target = filedialog.asksaveasfilename(
            defaultextension=".html", filetypes=[("HTML files", "*.html")]
        )
        if not target:
            return
        try:
            extract_layout_html(self.pdf_path, target)
            self.status.config(text=f"Layout saved to {target}")
            messagebox.showinfo(
                "Done", f"Layout saved to:\n{target}\nOpen it in any browser."
            )
        except Exception as exc:
            messagebox.showerror("Error", f"Layout extraction failed:\n{exc}")

    def save_page_png_action(self):
        if not self._require_pdf():
            return
        page_number = simpledialog.askinteger(
            "Page", "Page number to save:", min=1, parent=self
        )
        if page_number is None:
            return
        target = filedialog.asksaveasfilename(
            defaultextension=".png", filetypes=[("PNG files", "*.png")]
        )
        if not target:
            return
        try:
            render_page_png(self.pdf_path, target, page_number=page_number)
            self.status.config(text=f"Page saved to {target}")
            messagebox.showinfo("Done", f"Page image saved to:\n{target}")
        except Exception as exc:
            messagebox.showerror("Error", f"Could not save the page:\n{exc}")

    def mistral_ocr_action(self):
        if not self._require_pdf():
            return
        folder = filedialog.askdirectory()
        if not folder:
            return
        self.status.config(text="Mistral OCR is running, please wait...")
        self.update_idletasks()
        try:
            pages = save_mistral_ocr_output(self.pdf_path, folder)
            preview = "\n\n".join(
                f"--- Page {page.index + 1} ---\n{page.markdown}" for page in pages
            )
            self._set_output(preview[:5000])
            self.status.config(text=f"Saved {len(pages)} page(s) to {folder}")
        except Exception as exc:
            self.status.config(text="Ready")
            messagebox.showerror("Mistral OCR Error", str(exc))

    def tesseract_ocr_action(self):
        if not self._require_pdf():
            return
        folder = filedialog.askdirectory()
        if not folder:
            return
        self.status.config(text="OCR is running, please wait...")
        self.update_idletasks()
        try:
            pages = ocr_pdf(self.pdf_path, lang="ara+eng")
            content = pages_to_text(pages)
            target = Path(folder) / "ocr_output.txt"
            target.write_text(content, encoding="utf-8")
            self._set_output(content[:5000])
            self.status.config(text=f"OCR saved to {target}")
        except Exception as exc:
            self.status.config(text="Ready")
            messagebox.showerror(
                "OCR Error",
                f"{exc}\n\nMake sure Tesseract is installed in "
                "C:\\Program Files\\Tesseract-OCR, that the 'ara' language data "
                "is in its tessdata folder, and that pytesseract is installed "
                "(pip install pytesseract pillow).",
            )

    def ocr_layout_html_action(self):
        if not self._require_pdf():
            return
        target = filedialog.asksaveasfilename(
            defaultextension=".html", filetypes=[("HTML files", "*.html")]
        )
        if not target:
            return
        self.status.config(text="OCR Layout is running, please wait...")
        self.update_idletasks()
        try:
            extract_ocr_layout_html(self.pdf_path, target)
            self.status.config(text=f"Saved to {target}")
            messagebox.showinfo(
                "Done",
                f"OCR layout saved to:\n{target}\nOpen it in any browser.",
            )
        except Exception as exc:
            self.status.config(text="Ready")
            messagebox.showerror("OCR Layout Error", str(exc))

    def word_export_action(self):
        if not self._require_pdf():
            return
        target = filedialog.asksaveasfilename(
            defaultextension=".docx", filetypes=[("Word files", "*.docx")]
        )
        if not target:
            return
        self.status.config(text="Word export is running, please wait...")
        self.update_idletasks()
        try:
            extract_word_docx(self.pdf_path, target)
            self.status.config(text=f"Saved to {target}")
            messagebox.showinfo("Done", f"Word document saved to:\n{target}")
        except Exception as exc:
            self.status.config(text="Ready")
            messagebox.showerror("Word Export Error", str(exc))


if __name__ == "__main__":
    PDFExtractorApp().mainloop()
