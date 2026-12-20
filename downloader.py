import os
import re
import sys
from pathlib import Path

import yt_dlp


def main() -> int:
    url = os.environ.get("MEDIA_URL", "").strip()
    output_format = os.environ.get("OUTPUT_FORMAT", "mp4").strip().lower()

    if not re.match(r"^https?://", url, flags=re.IGNORECASE):
        print("エラー: http:// または https:// で始まるURLを指定してください。")
        return 2
    if output_format not in {"mp4", "mp3"}:
        print("エラー: 形式は mp4 または mp3 を指定してください。")
        return 2

    output_dir = Path("output")
    output_dir.mkdir(parents=True, exist_ok=True)

    options = {
        "outtmpl": str(output_dir / "%(title).160B [%(id)s].%(ext)s"),
        "noplaylist": True,
        "windowsfilenames": True,
        "restrictfilenames": True,
        "quiet": False,
        "no_warnings": False,
        "overwrites": True,
        "continuedl": False,
    }

    if output_format == "mp3":
        options.update({
            "format": "bestaudio/best",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
        })
    else:
        options.update({
            "format": "bestvideo*+bestaudio/best",
            "merge_output_format": "mp4",
        })

    print("メディア情報を確認しています…")
    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=False)
            if not info:
                print("メディア情報を取得できませんでした。")
                return 1
            print(f"タイトル: {info.get('title', '不明')}")
            print(f"長さ: {info.get('duration_string', '不明')}")
            print("ダウンロードを開始します…")
            ydl.download([url])
    except Exception as exc:
        print(f"処理に失敗しました: {exc}")
        return 1

    files = [p for p in output_dir.iterdir() if p.is_file()]
    if not files:
        print("出力ファイルが見つかりません。")
        return 1
    print("完了:")
    for path in files:
        print(f"- {path.name} ({path.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
