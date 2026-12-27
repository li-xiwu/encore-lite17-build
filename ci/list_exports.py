"""从系统库 (dyld cache) 生成接口名清单，与 tweak/ios17/reference.py 相同，但不需要 SDK，也不留下系统库。

  python3 ci/list_exports.py <含 dyld_shared_cache_arm64e 的文件夹> <新的输出文件夹>

输出 have.txt.xz 和 libswiftDarwin.dylib.tbd.xz，只有库路径和接口名。需要 numpy。
"""
import lzma
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'tweak/ios17'), str(ROOT / 'scripts')]
import build_ios16_tbds as stubs  # noqa: E402
import reference  # noqa: E402


def main():
    cache, out = Path(sys.argv[1]) / 'dyld_shared_cache_arm64e', Path(sys.argv[2])
    out.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as work:
        stubs.OUT, stubs.wanted = Path(work) / 'tbds', reference.public
        sys.argv = ['x', '--cache', str(cache)]
        stubs.main()
        have = reference.every(stubs.OUT.glob('*.tbd'))
        assert len(have) > 1_000_000 and '_OBJC_CLASS_$_UIView' in have, '清单不完整'
        (out / 'have.txt.xz').write_bytes(lzma.compress('\n'.join(sorted(have)).encode(), preset=3))
        (out / 'libswiftDarwin.dylib.tbd.xz').write_bytes(lzma.compress((stubs.OUT / 'libswiftDarwin.dylib.tbd').read_bytes()))
    print('接口清单', len(have), '个名字')


if __name__ == '__main__':
    main()
