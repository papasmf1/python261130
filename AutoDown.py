from pathlib import Path
import shutil

downloads = Path(r"C:\Users\student\Downloads")

categories = {
    "images": {".jpg", ".jpeg"},
    "data": {".csv", ".xlsx"},
    "docs": {".txt", ".doc", ".pdf"},
    "archive": {".zip", ".exe"},
}

if not downloads.is_dir():
    raise FileNotFoundError(f"다운로드 폴더가 없습니다: {downloads}")

for folder in categories:
    (downloads / folder).mkdir(exist_ok=True)

for file in downloads.iterdir():
    if not file.is_file():
        continue

    for folder, extensions in categories.items():
        if file.suffix.lower() not in extensions:
            continue

        destination = downloads / folder / file.name

        if destination.exists():
            print(f"건너뜀: 이미 존재함 - {destination}")
            break

        try:
            shutil.move(str(file), str(destination))
            print(f"이동 완료: {file.name} → {folder}")
        except OSError as error:
            print(f"이동 실패: {file.name} - {error}")
        break
