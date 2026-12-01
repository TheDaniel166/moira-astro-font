# Copyright 2026 Moira Astro contributors. SIL OFL 1.1; see OFL.txt.
"""Temporarily register the candidate for native app testing; no registry install.

Keep this process open while Word exports the specimen. Send Enter to remove
the exact resource in finally. Existing fonts and user documents are not edited.
"""
from pathlib import Path
import ctypes,sys
ROOT=Path(__file__).resolve().parents[1]
path=str(ROOT/'fonts/MoiraAstro-Regular.ttf')
gdi=ctypes.WinDLL('gdi32',use_last_error=True);user=ctypes.WinDLL('user32',use_last_error=True)
add=gdi.AddFontResourceExW;add.argtypes=[ctypes.c_wchar_p,ctypes.c_uint,ctypes.c_void_p];add.restype=ctypes.c_int
remove=gdi.RemoveFontResourceExW;remove.argtypes=add.argtypes;remove.restype=ctypes.c_bool
notify=user.SendNotifyMessageW;notify.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_size_t,ctypes.c_ssize_t]
registered=False
try:
    count=add(path,0,None);assert count==1, 'Candidate could not be registered for this session'
    registered=True;notify(0xffff,0x001D,0,0)
    print('Candidate temporarily registered for native Word testing; press Enter after closing the QA document.',flush=True)
    sys.stdin.readline()
finally:
    if registered:
        assert remove(path,0,None),'Temporary font cleanup failed'
        notify(0xffff,0x001D,0,0)
        print('Exact temporary font resource removed; no persistent font installation was made.',flush=True)
