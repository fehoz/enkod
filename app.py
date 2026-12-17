"""enkod - encode and decode text as Base64, Base64-URL, URL percent-encoding, HTML entities or hex."""
import base64
import binascii
import html
import json
import os
import tkinter as tk
from tkinter import ttk
import urllib.parse

APP = "enkod"


def config_dir():
    """Return (and create) the per-user config directory for this app."""
    if os.name == "nt":
        base = os.environ.get("APPDATA", os.path.expanduser("~"))
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, APP)
    os.makedirs(path, exist_ok=True)
    return path


def _b64url_decode(text):
    text = "".join(text.split())
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def _hex_decode(text):
    cleaned = text.replace("0x", " ").replace(",", " ")
    return bytes.fromhex("".join(cleaned.split()))


def _utf8(raw):
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("decoded bytes are not valid UTF-8 text")


# Each mode maps to (encode, decode); both take and return str.
CODECS = {
    "Base64": (
        lambda s: base64.b64encode(s.encode("utf-8")).decode("ascii"),
        lambda s: _utf8(base64.b64decode("".join(s.split()), validate=True)),
    ),
    "Base64-URL": (
        lambda s: base64.urlsafe_b64encode(s.encode("utf-8")).decode("ascii").rstrip("="),
        lambda s: _utf8(_b64url_decode(s)),
    ),
    "URL percent": (
        lambda s: urllib.parse.quote(s, safe=""),
        lambda s: urllib.parse.unquote(s, errors="strict"),
    ),
    "HTML entities": (
        lambda s: html.escape(s, quote=True).encode("ascii", "xmlcharrefreplace").decode("ascii"),
        html.unescape,
    ),
    "Hex": (
        lambda s: s.encode("utf-8").hex(" "),
        lambda s: _utf8(_hex_decode(s)),
    ),
}


def convert(text, mode, decode):
    """Convert text; raises ValueError with a readable message on bad input."""
    func = CODECS[mode][1 if decode else 0]
    try:
        return func(text)
    except (binascii.Error, UnicodeError) as exc:
        raise ValueError(str(exc) or "input is not valid for this mode")


class Enkod(ttk.Frame):
    def __init__(self, root):
        super().__init__(root, padding=8)
        self.pack(fill="both", expand=True)
        self.state_file = os.path.join(config_dir(), "state.json")
        saved = self.load_state()
        self.mode = tk.StringVar(value=saved.get("mode", "Base64"))
        self.decode = tk.BooleanVar(value=saved.get("decode", False))
        self.status = tk.StringVar()
        self.build()
        self.input.bind("<<Modified>>", self.on_modified)
        self.mode.trace_add("write", lambda *_: self.refresh())
        self.decode.trace_add("write", lambda *_: self.refresh())
        root.bind("<Control-l>", lambda e: self.swap())
        root.bind("<Control-d>", lambda e: self.decode.set(not self.decode.get()))
        root.bind("<Control-Shift-C>", lambda e: self.copy_output())
        root.protocol("WM_DELETE_WINDOW", lambda: (self.save_state(), root.destroy()))

    def build(self):
        bar = ttk.Frame(self)
        bar.pack(fill="x")
        ttk.Label(bar, text="Mode").pack(side="left")
        ttk.Combobox(bar, textvariable=self.mode, values=list(CODECS), state="readonly",
                     width=14).pack(side="left", padx=6)
        ttk.Radiobutton(bar, text="Encode", variable=self.decode, value=False).pack(side="left", padx=4)
        ttk.Radiobutton(bar, text="Decode", variable=self.decode, value=True).pack(side="left", padx=4)
        ttk.Button(bar, text="Swap", command=self.swap).pack(side="right")
        ttk.Button(bar, text="Copy output", command=self.copy_output).pack(side="right", padx=6)
        ttk.Label(self, text="Input").pack(anchor="w", pady=(8, 0))
        self.input = self.make_text(height=8)
        ttk.Label(self, text="Output").pack(anchor="w", pady=(8, 0))
        self.output = self.make_text(height=8)
        self.output.config(state="disabled")
        self.error = tk.Label(self, textvariable=self.status, fg="#b00020", anchor="w")
        self.error.pack(fill="x", pady=(6, 0))

    def make_text(self, height):
        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True)
        text = tk.Text(frame, height=height, width=70, wrap="word", undo=True)
        bar = ttk.Scrollbar(frame, command=text.yview)
        text.config(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        text.pack(side="left", fill="both", expand=True)
        return text

    def on_modified(self, _event):
        if self.input.edit_modified():
            self.input.edit_modified(False)
            self.refresh()

    def refresh(self):
        source = self.input.get("1.0", "end-1c")
        try:
            result, message = convert(source, self.mode.get(), self.decode.get()), ""
        except ValueError as exc:
            result, message = "", "Cannot %s as %s: %s" % (
                "decode" if self.decode.get() else "encode", self.mode.get(), exc)
        self.set_output(result)
        self.status.set(message)

    def set_output(self, value):
        self.output.config(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", value)
        self.output.config(state="disabled")

    def swap(self):
        """Move the output into the input and flip the direction."""
        result = self.output.get("1.0", "end-1c")
        if self.status.get():
            result = self.input.get("1.0", "end-1c")
        self.input.delete("1.0", "end")
        self.input.insert("1.0", result)
        self.decode.set(not self.decode.get())

    def copy_output(self):
        self.clipboard_clear()
        self.clipboard_append(self.output.get("1.0", "end-1c"))

    def load_state(self):
        try:
            with open(self.state_file, encoding="utf-8") as handle:
                data = json.load(handle)
            return data if data.get("mode") in CODECS else {}
        except (OSError, ValueError, AttributeError):
            return {}

    def save_state(self):
        try:
            with open(self.state_file, "w", encoding="utf-8") as handle:
                json.dump({"mode": self.mode.get(), "decode": self.decode.get()}, handle)
        except OSError:
            pass


def main():
    root = tk.Tk()
    root.title("enkod")
    root.minsize(520, 420)
    Enkod(root)
    root.mainloop()


if __name__ == "__main__":
    main()
