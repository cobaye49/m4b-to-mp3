# M4B to MP3 Chapter Converter

A simple Python script to convert M4B audiobooks into individual MP3 files, with one file per chapter.

The script uses FFmpeg to extract audiobook chapters, preserve metadata, and embed cover artwork into each generated MP3 file.

## Features

- **Automatic chapter detection** – Detects chapters directly from the M4B file.
- **Individual MP3 files** – Creates one MP3 file for each audiobook chapter.
- **Embedded cover artwork** – Extracts the audiobook cover and embeds it into every MP3 file when available.
- **Metadata preservation** – Transfers available audiobook information, including title, author, album, date, and chapter number.
- **Adjustable audio quality** – Choose between 128, 192, or 256 kbit/s.
- **Resume support** – Skips existing non-empty MP3 files when running the script again.
- **No external Python packages** – Only Python 3 and FFmpeg are required.

## Requirements

Before using the script, make sure the following software is installed:

- Python 3
- FFmpeg (including FFprobe)

### Install dependencies

**Fedora**

```bash
sudo dnf install python3 ffmpeg
```

**Debian / Ubuntu**

```bash
sudo apt update
sudo apt install python3 ffmpeg
```

**Arch Linux**

```bash
sudo pacman -S python ffmpeg
```

**Windows**

1. Install Python 3 from [python.org](https://www.python.org/downloads/).
2. Install FFmpeg and make sure both `ffmpeg` and `ffprobe` are available in your system PATH.

To verify the installation, run:

```bash
python3 --version
ffmpeg -version
ffprobe -version
```

On Windows, use `python` instead of `python3` if necessary.

## Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/m4b-to-mp3.git
```

Enter the project directory:

```bash
cd m4b-to-mp3
```

No additional Python packages are required.

## Usage

Run the script:

```bash
python3 m4b_to_mp3.py
```

On Windows:

```bash
python m4b_to_mp3.py
```

### Step 1 – Select your audiobook

When prompted, enter the path to your M4B file.

```text
Enter the M4B file path: /home/user/audiobooks/my-audiobook.m4b
```

You can also drag and drop the file into the terminal, then press Enter.

### Step 2 – Choose audio quality

Select your preferred MP3 bitrate:

```text
Audio quality:
1 - 128 kbit/s
2 - 192 kbit/s (recommended)
3 - 256 kbit/s

Select quality [2]:
```

Press Enter to use the default setting of 192 kbit/s.

### Step 3 – Conversion

The script automatically detects the chapters and starts converting them.

Example output:

```text
Audiobook information:
Title: My Audiobook
Author: John Doe
Chapters: 24
Audio quality: 192k
Cover art: Found
Output folder: /home/user/audiobooks/my-audiobook_MP3

Starting conversion...

[1/24] Converting: Chapter 1
[2/24] Converting: Chapter 2
[3/24] Converting: Chapter 3
```

## Output

The converted files are saved in a new folder next to the original audiobook.

For example:

```text
audiobooks/
├── my-audiobook.m4b
└── my-audiobook_MP3/
    ├── cover.jpg
    ├── 001 - Chapter 1.mp3
    ├── 002 - Chapter 2.mp3
    ├── 003 - Chapter 3.mp3
    └── ...
```

Each MP3 file contains its own chapter metadata and embedded cover artwork when a compatible embedded cover is detected.

## Resume interrupted conversions

If the conversion is interrupted, simply run the script again and select the same audiobook.

Existing non-empty MP3 files are skipped automatically. Only missing or failed chapter files are processed again.

**Note:** Existing files are skipped based on their presence and file size. The script does not verify whether they were generated with the same audio quality or metadata settings.

## Audio quality

The available bitrates are:

| Bitrate | Description |
|---|---|
| 128 kbit/s | Smaller files |
| 192 kbit/s | Recommended balance between quality and file size |
| 256 kbit/s | Higher bitrate and larger files |

All files are encoded using the LAME MP3 encoder provided by FFmpeg.

## Limitations

- The source M4B file must contain detectable chapter information.
- The script uses the first audio stream.
- Cover extraction currently supports embedded artwork identified by FFprobe as an attached picture.
- If no compatible embedded cover is detected, the MP3 files are generated without cover artwork.
- Existing non-empty MP3 files are skipped without content verification.
- Conversion is performed using lossy MP3 encoding.

## Troubleshooting

### FFmpeg or FFprobe not found

Make sure FFmpeg is installed and that both executables are available in your system PATH.

### No chapters detected

Some M4B files do not contain chapter metadata. The script requires chapter information to split the audiobook automatically.

### No cover artwork detected

The source file may not contain embedded artwork in a format recognized by the script.

### A chapter conversion fails

The script reports the error and continues with the remaining chapters. Run it again later to retry missing or failed chapters.

## License

This project is distributed under the MIT License. See the [LICENSE](LICENSE) file for details.

## Contributing

Contributions, suggestions, and bug reports are welcome!

Feel free to open an issue or submit a pull request.

---

**Made with Python and FFmpeg.**
