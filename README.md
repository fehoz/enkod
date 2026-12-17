# enkod
Paste text, pick a format, and enkod converts it to or from Base64, Base64-URL, percent-encoding, HTML entities or hex as you type.

Paste text on top, read the result underneath. It converts as you type, in both directions.

## Quick start

```
python3 app.py
```

Or grab `enkod.pyz` from the Releases page and run:

```
python3 enkod.pyz
```

## Requirements

- Python 3.8 or newer, with Tk available.
- Debian and Ubuntu split Tk into its own package: `sudo apt install python3-tk`.
- macOS and Windows installers from python.org already include Tk.
- Nothing from PyPI. Standard library only.

## What it does

| Mode | Encode | Decode |
|------|--------|--------|
| Base64 | UTF-8 bytes to padded Base64 | Strict, whitespace is ignored |
| Base64-URL | Uses `-` and `_`, padding removed | Accepts input with or without padding |
| URL percent | Every reserved character is escaped, including `/` and `?` | Reverses `%XX` sequences |
| HTML entities | Escapes `< > & "` and writes non-ASCII as `&#NNN;` | Understands named and numeric entities |
| Hex | Lowercase byte pairs separated by spaces | Accepts spaces, commas and `0x` prefixes |

Text is always treated as UTF-8. If you decode something whose bytes are not valid UTF-8 (a PNG header, say), enkod tells you instead of printing garbage.

## Using it

1. Pick a mode from the drop-down.
2. Choose Encode or Decode.
3. Type or paste into the top box. The bottom box updates on every keystroke.
4. Press Copy output to put the result on the clipboard.

The Swap button moves the output into the input box and flips the direction. That makes round trips quick: encode something, press Swap, and you should see your original text come back out.

When the input is not valid for the chosen mode, the output box is emptied and a red line below it explains why. For example, decoding `!!!` as Base64 reports a non-Base64 digit. If Swap is pressed while an error is showing, your input stays where it is and only the direction flips, so nothing you typed is lost.

## Worked examples

Encoding the text `café & crème` in each mode gives:

- Base64: `Y2Fmw6kgJiBjcsOobWU=`
- Base64-URL: `Y2Fmw6kgJiBjcsOobWU`
- URL percent: `caf%C3%A9%20%26%20cr%C3%A8me`
- HTML entities: `caf&#233; &amp; cr&#232;me`
- Hex: `63 61 66 c3 a9 20 26 20 63 72 c3 a8 6d 65`

A few everyday uses:

- Inspecting the payload of a token. Choose Base64-URL and Decode, then paste one dot-separated segment at a time; the JSON inside comes out readable.
- Building a query-string value. Choose URL percent and Encode, paste the raw value, and copy the result into your link.
- Cleaning up scraped markup. Choose HTML entities and Decode to turn `&eacute;` and `&#8217;` back into real characters.
- Looking at what bytes a string really contains. Choose Hex and Encode to see the UTF-8 sequence for an accented letter or an emoji.

## Design notes

Each mode is just a pair of small functions in a dictionary near the top of `app.py`, so adding a format means adding one entry. The conversion function is separate from the window code, which keeps it easy to call from a script or a quick test.

## Keyboard shortcuts

| Keys | Action |
|------|--------|
| Ctrl+L | Swap input and output |
| Ctrl+D | Toggle between Encode and Decode |
| Ctrl+Shift+C | Copy the output box |

Ordinary Ctrl+C, Ctrl+V and Ctrl+Z work inside the input box. On macOS the shortcuts use the Control key, not Command.

## Where state is kept

enkod remembers the last mode and direction, nothing else. Your text is never written to disk.

- Linux and macOS: `~/.config/enkod/state.json`
- Windows: `%APPDATA%\enkod\state.json`

Delete that file to go back to the defaults. A corrupt file is ignored.

## Troubleshooting

- **"No module named _tkinter" or "No module named tkinter".** Your Python was built without Tk. Install the python3-tk package on Linux, or use the installer from python.org on macOS.
- **The window never appears on a remote server.** Tk needs a display. Over SSH, enable X forwarding or run enkod on a machine with a desktop session.
- **Decoding Base64 fails with a stray character.** Check for quotes, a `data:` prefix or a trailing full stop copied along with the text. Only the Base64 characters themselves belong in the input box.
- **Hex output looks spaced out.** That is deliberate, because pairs are easier to read. Remove the spaces in any editor if your target wants one long string; the decoder accepts both forms.
- **The mode resets every launch.** The state file could not be written. Make sure your home directory, or the APPDATA folder on Windows, is writable.

## Limitations

- Everything is text. There is no way to load a file or decode Base64 into a binary download.
- Very large inputs (several megabytes) will make typing feel slow, because the output is recomputed on each edit and Tk text widgets are not fast.
- Hex decoding does not guess other character sets; bytes must form UTF-8.
- URL percent mode encodes spaces as `%20`, not `+`. Form-style `+` handling is not offered.
- HTML entity encoding targets text content and attribute values. It is not a sanitiser, so do not rely on it for security decisions.
- No drag and drop, and no theme switching beyond what your platform's Tk provides.

## FAQ

**Why does my Base64-URL output have no trailing equals signs?**
That is the common convention for tokens and URLs. Decoding adds the padding back automatically.

**Can I decode Base64 that spans several lines?**
Yes. Line breaks and spaces are stripped before decoding.

**The window opens but the text looks tiny on my high-DPI display.**
Tk follows system scaling inconsistently. Setting `GDK_SCALE` or a Tk scaling option in your environment usually helps. enkod does not override it.

**Is anything sent over the network?**
No. The program never opens a socket.

## Roadmap

- Optional file input and output for binary data.
- A form-encoding variant of URL percent mode.
- More modes such as Base32 and quoted-printable.

## License

MIT.
