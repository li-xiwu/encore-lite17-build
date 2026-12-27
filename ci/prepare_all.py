"""把各系统的接口清单放到编译脚本要读的位置，并从 SDK 生成 build/ios17/sdk.txt。

  python3 ci/prepare_all.py <文件夹>    里面是 ref-17.0、ref-17.2 等；17.1 用仓库里的 ci/ref-17.1
  加 --check 只核对清单，不需要 Xcode
"""
import lzma
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'tweak/ios17'), str(ROOT / 'scripts')]
NEEDED = ('17.0', '17.1', '17.2', '17.3', '18.6')
MUTEX = '_$s15Synchronization5MutexVMn'                       # 类型 Mutex，iOS 18 才有


def main():
    given = Path(sys.argv[1])
    for version in NEEDED:
        source = ROOT / 'ci/ref-17.1' if version == '17.1' else given / ('ref-' + version)
        have = lzma.decompress((source / 'have.txt.xz').read_bytes())
        darwin = lzma.decompress((source / 'libswiftDarwin.dylib.tbd.xz').read_bytes())
        names = set(have.decode().split('\n'))
        assert len(names) > 1_000_000 and b'\r' not in have and '_OBJC_CLASS_$_UIView' in names, version + ' 清单不完整'
        assert (MUTEX in names) == version.startswith('18'), version + ' 清单不是这个系统的'
        assert b"install-name: '/usr/lib/swift/libswiftDarwin.dylib'" in darwin, version + ' libswiftDarwin 清单不对'
        print(version, len(names), '个名字')
        if '--check' in sys.argv:
            continue
        ref = ROOT / 'build/ios17/ref' / version
        (ref / 'tbds').mkdir(parents=True, exist_ok=True)
        (ref / 'have.txt').write_bytes(have)
        (ref / 'tbds/libswiftDarwin.dylib.tbd').write_bytes(darwin)
    if '--check' in sys.argv:
        return
    # 与 reference.py 末尾相同
    import reference
    base = Path(subprocess.check_output(['xcrun', '--sdk', 'iphoneos', '--show-sdk-path'], text=True).strip())
    folders = ('System/Library/Frameworks', 'System/Library/SubFrameworks', 'usr/lib')
    sdk = reference.every(p for d in folders for p in (base / d).rglob('*.tbd'))
    (ROOT / 'build/ios17/sdk.txt').write_text('\n'.join(sorted(sdk)))
    print('SDK', base.name, len(sdk), '个名字')


if __name__ == '__main__':
    main()
