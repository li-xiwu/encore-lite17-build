"""把 ci/ref-17.1 里压缩的接口清单放到编译脚本要读的位置，代替 tweak/ios17/reference.py。

  python3 ci/prepare.py          在 Mac 上：还会从 SDK 生成 build/ios17/sdk.txt
  python3 ci/prepare.py --check  只核对清单，不需要 Xcode

清单由 reference.py 的同一套函数在 Windows 上从 17.1.2 的系统库生成，里面只有库路径和接口名。
"""
import lzma
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = '17.1'
SOURCE = ROOT / 'ci' / ('ref-' + VERSION)
sys.path[:0] = [str(ROOT / 'tweak/ios17'), str(ROOT / 'scripts')]


def main():
    have = lzma.decompress((SOURCE / 'have.txt.xz').read_bytes())
    darwin = lzma.decompress((SOURCE / 'libswiftDarwin.dylib.tbd.xz').read_bytes())
    names = set(have.decode().split('\n'))
    # 抽查：17.1 该有的要有，18 才有的不能有
    assert len(names) > 1_000_000 and b'\r' not in have, '清单不完整'
    assert '_OBJC_CLASS_$_UIView' in names and '_$s11Observation0A9RegistrarVMn' in names, '清单缺基本接口'
    assert '_$s15Synchronization5MutexVMn' not in names, '清单不是 iOS 17 的'
    assert b"install-name: '/usr/lib/swift/libswiftDarwin.dylib'" in darwin, 'libswiftDarwin 清单不对'
    print('接口清单', len(names), '个名字')
    if '--check' in sys.argv:
        return
    ref = ROOT / 'build/ios17/ref' / VERSION
    (ref / 'tbds').mkdir(parents=True, exist_ok=True)
    (ref / 'have.txt').write_bytes(have)
    (ref / 'tbds/libswiftDarwin.dylib.tbd').write_bytes(darwin)
    # 与 reference.py 末尾相同
    import reference
    base = Path(subprocess.check_output(['xcrun', '--sdk', 'iphoneos', '--show-sdk-path'], text=True).strip())
    folders = ('System/Library/Frameworks', 'System/Library/SubFrameworks', 'usr/lib')
    sdk = reference.every(p for d in folders for p in (base / d).rglob('*.tbd'))
    (ROOT / 'build/ios17/sdk.txt').write_text('\n'.join(sorted(sdk)))
    print('SDK', base.name, len(sdk), '个名字')


if __name__ == '__main__':
    main()
