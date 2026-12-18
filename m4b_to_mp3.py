
#!/usr/bin/env python3

"""
M4B to MP3 Chapter Converter

Convert an M4B audiobook into separate MP3 files,
one file per chapter, while preserving metadata and cover art.
"""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


QUALITIES = {
    "1": "128k",
    "2": "192k",
    "3": "256k",
}


def run_command(command):
    """Run an external command and return its result."""
    return subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True,
    )


def check_dependencies():
    """Check that FFmpeg and FFprobe are installed."""
    missing = [
        tool for tool in ("ffmpeg", "ffprobe")
        if shutil.which(tool) is None
    ]

    if missing:
        sys.exit(
            "Missing dependencies: "
            + ", ".join(missing)
            + ". Please install FFmpeg."
        )


def probe_file(source):
    """Read audiobook metadata, streams and chapters."""
    result = run_command([
        "ffprobe",
        "-v", "error",
        "-show_format",
        "-show_streams",
        "-show_chapters",
        "-of", "json",
        str(source),
    ])

    return json.loads(result.stdout)


def get_metadata(data, source):
    """Extract audiobook metadata."""
    tags = data.get("format", {}).get("tags", {})

    return {
        "title": tags.get("title", source.stem),
        "artist": tags.get(
            "artist",
            tags.get("album_artist", tags.get("author", "")),
        ),
        "album": tags.get("album", tags.get("title", source.stem)),
        "date": tags.get("date", tags.get("year", "")),
    }


def extract_cover(source, streams, output):
    """Extract embedded cover art, if available."""
    cover_stream = next(
        (
            stream for stream in streams
            if stream.get("disposition", {}).get("attached_pic") == 1
        ),
        None,
    )

    if cover_stream is None:
        return None

    cover_path = output / "cover.jpg"

    result = subprocess.run([
        "ffmpeg",
        "-hide_banner",
        "-loglevel", "error",
        "-y",
        "-i", str(source),
        "-map", f"0:{cover_stream['index']}",
        "-frames:v", "1",
        "-q:v", "2",
        str(cover_path),
    ], capture_output=True, text=True)

    if result.returncode == 0 and cover_path.exists():
        if cover_path.stat().st_size > 0:
            return cover_path

    cover_path.unlink(missing_ok=True)
    return None


def sanitize_filename(name):
    """Remove characters that are invalid in filenames."""
    name = re.sub(r'[\\/:*?"<>|]', "_", name)
    name = name.strip().strip(".")
    return name or "Untitled Chapter"


def choose_quality():
    """Ask the user to select the MP3 bitrate."""
    print("\nAudio quality:")
    print("1 - 128 kbit/s")
    print("2 - 192 kbit/s (recommended)")
    print("3 - 256 kbit/s")

    while True:
        choice = input("Select quality [2]: ").strip() or "2"

        if choice in QUALITIES:
            return QUALITIES[choice]

        print("Invalid choice. Please select 1, 2 or 3.")


def convert_chapter(
    source,
    destination,
    chapter,
    index,
    total,
    metadata,
    bitrate,
    cover,
):
    """Convert a single audiobook chapter to MP3."""
    start = float(chapter["start_time"])
    end = float(chapter["end_time"])
    duration = end - start

    title = chapter.get("tags", {}).get(
        "title",
        f"Chapter {index}",
    )

    command = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel", "error",
        "-y",
        "-i", str(source),
    ]

    if cover:
        command += ["-i", str(cover)]

    command += [
        "-ss", str(start),
        "-t", str(duration),
        "-map", "0:a:0",
        "-c:a", "libmp3lame",
        "-b:a", bitrate,
        "-id3v2_version", "3",
        "-metadata", f"title={title}",
        "-metadata", f"artist={metadata['artist']}",
        "-metadata", f"album={metadata['album']}",
        "-metadata", f"date={metadata['date']}",
        "-metadata", f"track={index}/{total}",
    ]

    if cover:
        command += [
            "-map", "1:v:0",
            "-c:v", "copy",
            "-disposition:v:0", "attached_pic",
            "-metadata:s:v", "title=Cover",
            "-metadata:s:v", "comment=Cover (front)",
        ]

    command.append(str(destination))

    run_command(command)


def main():
    """Main application entry point."""
    check_dependencies()

    raw_path = input("Enter the M4B file path: ").strip().strip('"')
    source = Path(raw_path).expanduser().resolve()

    if not source.is_file():
        sys.exit("Error: File not found.")

    print("\nAnalyzing audiobook...")

    try:
        data = probe_file(source)
    except subprocess.CalledProcessError as error:
        sys.exit(f"FFprobe error:\n{error.stderr}")

    chapters = data.get("chapters", [])
    streams = data.get("streams", [])

    if not chapters:
        sys.exit("Error: No chapters detected in this file.")

    if not any(stream.get("codec_type") == "audio" for stream in streams):
        sys.exit("Error: No audio stream detected in this file.")

    metadata = get_metadata(data, source)
    bitrate = choose_quality()

    output = source.parent / f"{source.stem}_MP3"
    output.mkdir(exist_ok=True)

    cover = extract_cover(source, streams, output)

    print("\nAudiobook information:")
    print(f"Title: {metadata['title']}")
    print(f"Author: {metadata['artist'] or 'Unknown'}")
    print(f"Chapters: {len(chapters)}")
    print(f"Audio quality: {bitrate}")
    print(f"Cover art: {'Found' if cover else 'Not found'}")
    print(f"Output folder: {output}")

    converted = 0
    skipped = 0
    failed = 0

    print("\nStarting conversion...\n")

    for index, chapter in enumerate(chapters, 1):
        title = chapter.get("tags", {}).get(
            "title",
            f"Chapter {index}",
        )

        safe_title = sanitize_filename(title)
        destination = output / f"{index:03d} - {safe_title}.mp3"

        if destination.exists() and destination.stat().st_size > 0:
            print(f"[{index}/{len(chapters)}] Skipped: {title}")
            skipped += 1
            continue

        print(f"[{index}/{len(chapters)}] Converting: {title}")

        try:
            convert_chapter(
                source,
                destination,
                chapter,
                index,
                len(chapters),
                metadata,
                bitrate,
                cover,
            )
            converted += 1

        except subprocess.CalledProcessError as error:
            destination.unlink(missing_ok=True)
            failed += 1
            print(f"Error converting chapter: {title}")
            print(error.stderr or "Unknown FFmpeg error.")
            print("This chapter can be retried on the next run.")

    print("\nConversion completed!")
    print("---------------------")
    print(f"Converted: {converted}")
    print(f"Skipped:   {skipped}")
    print(f"Failed:    {failed}")
    print(f"Output:    {output}")


if __name__ == "__main__":
    main()

