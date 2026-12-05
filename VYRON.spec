# VYRON PyInstaller spec. vgamepad bundles its matching ViGEmClient DLL.
from PyInstaller.utils.hooks import collect_all, collect_submodules

vg_datas, vg_binaries, vg_hiddenimports = collect_all('vgamepad')
hiddenimports = collect_submodules('hid') + vg_hiddenimports

a = Analysis(
    ['main.py'], pathex=[],
    binaries=vg_binaries,
    datas=vg_datas + [('vyron/resources', 'vyron/resources')],
    hiddenimports=hiddenimports, hookspath=[], hooksconfig={}, runtime_hooks=[],
    excludes=[], noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name='VYRON',
          debug=False, bootloader_ignore_signals=False, strip=False, upx=False,
          console=False, disable_windowed_traceback=False, argv_emulation=False,
          target_arch=None, codesign_identity=None, entitlements_file=None,
          icon='vyron/resources/icons/vyron.ico')
