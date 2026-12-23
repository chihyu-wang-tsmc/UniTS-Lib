#!/usr/bin/env python3
"""把分割的壓縮檔還原成作者的原始資料檔，並核對 figshare 公布的 MD5。

只用 Python 標準函式庫，Windows、macOS、Linux 都能跑：
    python dataset/restore.py            # 還原到 dataset/
    python dataset/restore.py 輸出資料夾
"""
import glob
import hashlib
import lzma
import os
import sys

# 檔名: (大小, MD5)，出自 https://doi.org/10.6084/m9.figshare.31338676
FILES = {
    "UniTS_Lib.npy": (1439687943, "e7b0d2c92851a5a2c6566efa5b305acf"),
    "da_reaction_0.npy": (100065703, "6045eebdf165d519f54dcd53d11f347e"),
}

here = os.path.dirname(os.path.abspath(__file__))
out_dir = sys.argv[1] if len(sys.argv) > 1 else here
os.makedirs(out_dir, exist_ok=True)


def restore(name, want_size, want_md5):
    parts = sorted(glob.glob(os.path.join(here, name + ".xz.part*")))
    if not parts:
        sys.exit("找不到分割檔 " + name + ".xz.part*")
    out = os.path.join(out_dir, name)
    tmp = out + ".tmp"
    decoder = lzma.LZMADecompressor()
    digest = hashlib.md5()
    size = 0
    try:
        with open(tmp, "wb") as dst:
            for part in parts:
                print("讀取", os.path.basename(part), flush=True)
                with open(part, "rb") as src:
                    for chunk in iter(lambda: src.read(1 << 20), b""):
                        data = decoder.decompress(chunk)
                        dst.write(data)
                        digest.update(data)
                        size += len(data)
        ok = decoder.eof and size == want_size and digest.hexdigest() == want_md5
    except (lzma.LZMAError, EOFError):
        ok = False
    if not ok:
        os.remove(tmp)
        sys.exit("還原失敗：" + name + " 的大小或 MD5 不符，請確認分割檔都下載完整")
    os.replace(tmp, out)
    print("完成，MD5 相符：", out)


for name, (size, md5) in FILES.items():
    restore(name, size, md5)
