"""Build the Canvas archive from the reviewed report and contribution log."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent


def build(root):
    files = [root / name for name in ('agent.py', 'slide_report.pdf', 'contributions.md')]
    missing = [p.name for p in files if not p.is_file()]
    if missing:
        raise SystemExit('Thiếu tệp nộp: ' + ', '.join(missing))
    if not files[1].read_bytes().startswith(b'%PDF-'):
        raise SystemExit('Kiểm tra định dạng slide_report.pdf')
    log = files[2].read_text(encoding='utf-8')
    if any(text in log for text in ('Chờ Hải', 'Chờ script', 'Chờ Kiên', 'Chưa nhận mã')):
        raise SystemExit('Cần hoàn tất và xác nhận contributions.md trước khi nộp.')
    for folder in ('verification', 'comparison'):
        files.extend(p for p in sorted((root / 'results' / folder).rglob('*'))
                     if p.is_file() and p.suffix.lower() in {'.csv', '.json', '.png', '.txt', '.svg'})
    out = root / 'AI_Warehouse_Group21.zip'
    if out.exists():
        raise SystemExit('Đã có ZIP. Hãy chuyển bản cũ sang nơi khác trước khi tạo lại.')
    with ZipFile(out, 'x', ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.relative_to(root))
    with ZipFile(out) as archive:
        if archive.testzip() is not None:
            raise RuntimeError('ZIP bị lỗi')
    return out


if __name__ == '__main__':
    print(build(ROOT))
