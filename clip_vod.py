#!/usr/bin/env python3
"""
clip_vod.py — Free open-source local VOD-to-9:16 vertical clipper.
Downloads only a target timestamp window via yt-dlp and renders a clean
1080x1920 vertical clip with blurred background + uncropped 16:9 center frame.
"""
import argparse
import pathlib
import subprocess
import tempfile


def main() -> None:
    parser = argparse.ArgumentParser(description="Cut a 9:16 vertical clip from any Twitch, Kick, or YouTube VOD URL.")
    parser.add_argument("--url", required=True, help="VOD URL (Twitch, Kick, YouTube)")
    parser.add_argument("--start", required=True, help="Start timestamp (HH:MM:SS)")
    parser.add_argument("--end", required=True, help="End timestamp (HH:MM:SS)")
    parser.add_argument("--out", default="clip_9x16.mp4", help="Output MP4 path")
    args = parser.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        raw_path = pathlib.Path(tmp) / "segment.mp4"
        subprocess.run(
            [
                "yt-dlp",
                "-f",
                "best[height<=1080]",
                "--download-sections",
                f"*{args.start}-{args.end}",
                "-o",
                str(raw_path),
                args.url,
            ],
            check=True,
        )

        fc = (
            "[0:v]split=2[bg0][fg0];"
            "[bg0]scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,gblur=sigma=30,eq=brightness=-0.22[bg];"
            "[fg0]scale=1080:608:flags=lanczos[fg];"
            "[bg][fg]overlay=0:656[v]"
        )
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(raw_path),
                "-filter_complex",
                fc,
                "-map",
                "[v]",
                "-map",
                "0:a?",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "20",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "160k",
                "-movflags",
                "+faststart",
                args.out,
            ],
            check=True,
        )
        print(f"Saved 9:16 clip to {args.out}")


if __name__ == "__main__":
    main()
