# -*- coding: utf-8 -*-
"""
Shakudokei (尺時計) - AI サービスの上限までどれくらい使ったかを、画面の端に輪で表示する細いパネル (Windows 10 / 11、Python 3.12 以降)
An English version of this text follows the Japanese one.

標準ライブラリだけで動く、この1ファイルのプログラムです。非公式のもので、Anthropic、OpenAI、Google、Sakana AI とは関係ありません。
どのサービスも最初はオフで、開いた窓か設定で選んだものだけを読みます。

読むもの (何も選んでいなくても読むのは、自分の設定だけ。Claude のフォルダーと、Codex と agy のプログラムは、あるかどうかだけを調べる)
  Claude : ~/.shakudokei/claude.json。5時間と週の使用率とリセット時刻。Claude Code の mod (下の MOD_FILES) か、このパネルが書く
           mod は、応答のたびに Claude Code から届く数字を書く。開いたときにセッションが覚えている数字も使う。デスクトップ版では、
           開いた直後と5分おきに、アプリ自身の使用量の道具 (get_usage。公式の説明は無い) にも聞く。答えなくなったら30分おきにし、一度も答えなければやめる
           mod を置くときと、まだ数字が無い間は、Claude のフォルダーの settings.json も開き、disableAllHooks の値だけを使う
  Codex  : インストール済みの Codex に、使用量だけを聞く (codex app-server の account/rateLimits/read)
           使ったかどうかは、~/.codex/sessions (CODEX_HOME があればその中) の記録ファイルの更新時刻で知る
           Codex から使用量が得られないとき (見つからない、サインインしていない、エラー、答えないなど) は、
           直近8日の記録の中を探し、使用量 (rate_limits) の部分だけを使う
  Antigravity : Google の Antigravity CLI (agy) に、使用量だけを聞く (agy usage --json)。先に説明の窓で同意を得る
           使ったかどうかは、~/.gemini の antigravity、antigravity-cli、antigravity-ide にある会話ファイル (transcript.jsonl) の更新時刻で知る。
           ファイルは開かない。最後にキーボードかマウスを使った時刻も Windows に聞く (何を押したかは分からない)
  Sakana AI : あなたが窓に入れた API キーで、使用量だけを問い合わせる。試験用。非公式の方法で、取得先は公開資料に載っていない。先に説明の窓で同意を得る
  Gemini、ChatGPT と、手入力を選んだ Antigravity、Sakana AI : 手で入力した数字だけ

起動するもの
  claude.exe       : Claude をオンにしていて、ターミナル版の Claude Code があるときだけ。claude -p /usage で使用量だけを聞く。
                     パネルを開いたとき、オンにしたとき、フォルダーを選んだとき、「今すぐ更新」を押したときと、5分おき。claude.json の数字が5分以内のものなら聞かない
                     (このパネルが聞いて書いたあとの「今すぐ更新」は、1分たっていれば聞く)。
                     聞けないときは5分、10分、30分と間を空け、サインインしていなければ、「今すぐ更新」か開き直すまで聞かない。
                     先に claude --version で版を確かめ (起動の間に1回と、更新されたとき)、2.1.287 より古ければ聞かない。画面は出さず、モデルは呼ばれず、
                     あなたのフックやプラグインも動かさない (--safe-mode)。自分のサインインを更新していることがあるので、2分たつまでは止めない。
                     パネルを終了しても止めず、そのあとは自分で終わるまで動く。
                     デスクトップ版が自分用に持つ claude.exe は使わない
  codex app-server : パネルを開いたとき、Codex をオンにしたときやその場所を選んだとき、5分おき、
                     Codex を使ったあとと、うまく聞けなかったあと (どちらも1分に1回まで)、「今すぐ更新」を押したとき。
                     答えずに終わったら、指定を減らして2回まで起動し直す。画面は出さない
                     codex.cmd の場合は、Windows の cmd.exe を通して起動する
  agy usage --json : Antigravity を自動にしたときだけ。「同意して表示する」か「もう一度確認」を押したとき、agy.exe を選んだときと、
                     Antigravity を使ったあと (会話ファイルが60秒変わらず、前回から5分以上たち、5分以内に PC を触っているとき)。「今すぐ更新」では、前回のあとに使っていて、
                     5分以上たっているときだけ。全部で1日40回まで (オフにして開き直すと、数え直す)。時間がたっただけでは動かさない。画面は出さず、AI は呼ばれない。
                     サインインしていない、古い、数字が無いと分かったら、「もう一度確認」まで動かさない。60秒で答えないか、パネルを終了したら止める
  taskkill.exe     : 起動した codex か agy が終わらないときだけ、その1つを止める
  公式ページはブラウザーで、保存先のフォルダーはエクスプローラーで、それぞれ押したときだけ開く

書くもの
  ~/.shakudokei/                                  設定 (config.json)、手入力 (manual.json)、エラーの記録 (error.log)
                                                  読めなかった設定は、名前に .bad を付けて残す
  ~/.shakudokei/claude.json                       Claude の使用率とリセット時刻、読んだ時刻。Claude を選んだときだけ。書くのは mod とこのパネル
  <Claude のフォルダー>/skills/shakudokei-link/   mod。Claude を選んだときだけ置く。古い版が置いてあれば、パネルを開いたときに書き直す
  <一時フォルダー>/shakudokei-claude-*            ターミナル版が出した文 (使用量のほか、動かしたフォルダーの場所や Claude Code の設定の一覧を含む) のファイルと、
                                                  Claude Code の作業用のフォルダー。1回ごとに消す。パネルを終了したときに残ったフォルダーは、10分以上たってから開いたときに消す
  ~/.shakudokei/antigravity.json                  agy から得た使用率とリセット時刻、読んだ時刻、動かした時刻と回数、うまくいかなかった理由の種類
  ~/.shakudokei/sakana.key                        Sakana AI の API キー。使えると確かめてから、Windows の機能 (DPAPI) で暗号化して書く。
                                                  同じ Windows ユーザーで動くほかのプログラムからは守れない
  ~/.shakudokei/sakana.json                       Sakana AI に最後に聞いた時刻と、休みの終わる時刻
  <一時フォルダー>/shakudokei-agy-*               agy の作業用の空のフォルダー。1回聞くごとに作り、終わったらすぐ消す
  <一時フォルダー>/shakudokei-codex-*             Codex の作業用。会話の題名を含むことがある。1回聞くごとに作り、終わったらすぐ消す。
                                                  途中で止まって残ったものは、agy のものも、次に開いたときに消す
  このほかに、起動した Claude Code、Codex、agy が、それぞれ自分のフォルダーに自分の設定や記録を書くことがある。agy は、1回ごとに小さな記録を残す

画面
  タスクバーと同じ仕組みで、画面の端をパネルの幅だけ確保する。ほかの窓を最大化したときの幅が、そのぶん狭くなる。終了すると元に戻る

通信
  このプログラムが自分で通信するのは、Sakana AI を自動にしたときの https://api.sakana.ai/v1/usage だけです。送るのは、あなたの API キーと、
  このプログラムの名前と版だけです。プロキシの設定は使いません。接続するときと、パネルを開いたとき、10分おき、「今すぐ更新」を押したとき (開き直しても、1分に1回まで) に聞きます。
  多すぎると言われたら30分休み (開き直しても同じ)、キーが使えないと言われたら、キーを入れ直すか「今すぐ更新」を押すか、開き直すまで聞きません。
  ほかには、どこにも通信しません。Codex は OpenAI と、Claude Code は Anthropic と、agy は Google と、それぞれ自分で通信します。
  あなたが入れた Sakana AI の API キーのほかに、サインインの情報は読みません。Claude Code は、使用量を聞かれたときに、自分のサインインを自分で更新することがあります。

消し方
  ••• → 設定… → 「すべて消して終了」で、上に書いたものをすべて消します。
  残るのは、このファイル、Claude Code や Codex や agy が自分で書いたもの、同じフォルダーにほかから置かれたファイル、空の skills フォルダーだけです。使用中で消せないものがあれば、場所を知らせます。
  Claude のスイッチをオフにすると、mod と claude.json だけを消します。Antigravity なら antigravity.json、Sakana AI なら sakana.key と sakana.json を消します。
  Sakana AI の API キーそのものは、Sakana AI のほうに残ります。

起動: このファイルをダブルクリック。••• か右クリックでメニューが出ます。
言葉は Windows の表示言語に合わせて日本語か英語になり、設定で変えられます。

----------------------------------------------------------------
Shakudokei - a slim panel at the edge of the screen that shows the usage limits of AI services as rings (Windows 10 / 11, Python 3.12 or later)

One file, standard library only. Unofficial, and not affiliated with Anthropic, OpenAI, Google or Sakana AI.
Every service is off at first. Only what you choose in the first window or in the settings is read.

What it reads (with nothing chosen, it reads only its own settings, and looks whether the Claude folder, the Codex program and agy exist)
  Claude : ~/.shakudokei/claude.json: percent used and reset time of the 5-hour and weekly limits, written by a Claude Code mod (MOD_FILES below) or by this panel.
           The mod writes what Claude Code reports after each response, and at the start what the session still remembers. In the desktop app it also asks
           the app's own usage tool (get_usage, not documented) right after a session opens and every 5 minutes. If the tool stops
           answering, it is asked every 30 minutes; if it never answers, no more.
           When it installs the mod and while there are no figures yet, it also opens settings.json of the Claude folder
           and uses only the value of disableAllHooks
  Codex  : asks the installed Codex for the usage figures only (account/rateLimits/read of codex app-server).
           Whether Codex was used is seen from the times of the log files in ~/.codex/sessions (or inside CODEX_HOME).
           When Codex gives no figures (not found, not signed in, an error, no answer), the logs of the last 8 days are searched
           and only their usage part (rate_limits) is used
  Antigravity : asks Google's Antigravity CLI (agy) for the usage figures only (agy usage --json), after you agreed in a window that explains it.
           Whether you used Antigravity is seen from the times of the conversation files (transcript.jsonl) in the folders antigravity, antigravity-cli
           and antigravity-ide of ~/.gemini. The files are not opened. Windows is also asked when a key or the mouse was last used (not which)
  Sakana AI : asks for the usage figures only, with the API key you enter in a window that explains it. Experimental and unofficial: the address is not in the public documents
  Gemini, ChatGPT, and Antigravity and Sakana AI if you choose to type : only the figures you type in

What it starts
  claude.exe       : only with Claude switched on and the terminal version of Claude Code installed. claude -p /usage asks for the usage figures only,
                     when the panel starts, when you switch Claude on or choose its folder, on "Refresh now" and every 5 minutes, but not while the figures in claude.json are less than 5 minutes old
                     (if this panel asked for them itself, "Refresh now" asks again after 1 minute).
                     When there are no figures it waits 5, 10, then 30 minutes. When it is not signed in, it is asked again only on "Refresh now" or at the next start.
                     Before that, claude --version tells its version (once per start of the panel, and after an update); versions before 2.1.287 are not asked.
                     No window appears, no model is called, and your own hooks and plugins do not run (--safe-mode).
                     It may be renewing its own sign-in, so it is not stopped before 2 minutes have passed. It is not stopped when the panel quits either, and then runs until it ends by itself.
                     The copy of claude.exe that the desktop app keeps for itself is never used
  codex app-server : when the panel starts, when you switch Codex on or choose where it is, every 5 minutes,
                     after Codex was used or a request failed (at most once a minute), and on "Refresh now".
                     If it ends without an answer, it is started again up to twice with fewer options. No window appears.
                     A codex.cmd is started through cmd.exe of Windows
  agy usage --json : only with Antigravity set to automatic: when you press "Agree and show" or "Check again" or choose agy.exe, and after you used Antigravity
                     (the conversation files unchanged for 60 seconds, the last run at least 5 minutes ago, and this PC touched within 5 minutes).
                     "Refresh now" runs it only if you used Antigravity since the last run and that was at least 5 minutes ago. At most 40 runs a day in all
                     (counted anew if you switch it off and restart the panel), and never just because time has passed. No window appears and no model is called. Once it turns out to be signed out, too old or without
                     figures, it is not run again until "Check again". It is stopped after 60 seconds without an answer, or when the panel quits
  taskkill.exe     : only when the codex or agy it started does not end, to stop that one
  Official pages open in the browser, and the data folder in Explorer, only when you press the button for it

What it writes
  ~/.shakudokei/                              settings (config.json), typed figures (manual.json), errors (error.log).
                                              A settings file that cannot be read is kept with .bad added to its name
  ~/.shakudokei/claude.json                   percentages and reset times of Claude and when they were read. Only when you choose Claude; written by the mod and this panel
  <Claude folder>/skills/shakudokei-link/     the mod, only when you choose Claude. An older version of it is replaced when the panel starts
  <temporary folder>/shakudokei-claude-*      a file with what the terminal version prints (the usage, but also the folder it ran in and lists of its settings), and a work folder
                                              for Claude Code. Deleted after each request. A folder left behind because the panel quit is deleted at a start at least 10 minutes later
  ~/.shakudokei/antigravity.json              percentages and reset times from agy, when they were read, when and how often agy was run, and the kind of failure
  ~/.shakudokei/sakana.key                    your Sakana AI API key. Written once it is known to work, encrypted by Windows (DPAPI).
                                              It is not protected from other programs of the same Windows user
  ~/.shakudokei/sakana.json                   when Sakana AI was last asked, and when a pause ends
  <temporary folder>/shakudokei-agy-*         empty work folder for agy. Made for each request and deleted right after it
  <temporary folder>/shakudokei-codex-*       work folder for Codex, which can hold conversation titles. Made for each request and deleted right after it.
                                              What a crash leaves behind, also of agy, is deleted at the next start
  Besides this, Claude Code, Codex and agy may write settings and logs of their own into their own folders when they are started. agy leaves a small log each time

The screen
  Like the taskbar, it reserves a strip as wide as the panel at the edge of the screen, so maximized windows get narrower. Quitting gives it back

Network
  This program itself contacts one address, https://api.sakana.ai/v1/usage, and only with Sakana AI set to automatic. It sends your API key and the name and
  version of this program, nothing else, and uses no proxy settings: when you connect, when the panel starts, every 10 minutes and on "Refresh now" (at most once a minute, also after a restart).
  Told that it asks too often, it pauses for 30 minutes, also after a restart. If the key is not accepted, it stops until you enter a key, press "Refresh now" or start the panel again.
  It contacts nobody else. Codex contacts OpenAI, Claude Code contacts Anthropic and agy contacts Google, each by itself.
  Apart from the Sakana AI key you enter, no sign-in data is read. Claude Code may renew its own sign-in when it is asked for the usage.

How to remove it
  ••• > Settings… > "Remove everything and quit" deletes all of the above.
  Only this file stays, what Claude Code, Codex and agy wrote themselves, files that others put into the same folders, and an empty skills folder. If something is in use and cannot be deleted, it tells you where it is.
  Switching Claude off deletes only the mod and claude.json; Antigravity, antigravity.json; Sakana AI, sakana.key and sakana.json.
  The Sakana AI key itself still exists at Sakana AI.

To start it, double-click this file. ••• or a right-click opens the menu.
"""
import os
import sys

# ここは、ほかの import より先に行う。このファイルと同じフォルダーにある同名の部品やプログラムを、誤って使わないようにする
os.environ["NoDefaultCurrentDirectoryInExePath"] = "1"
if sys.path and os.path.normcase(os.path.abspath(sys.path[0])) == os.path.normcase(os.path.dirname(os.path.abspath(__file__))):
    del sys.path[0]
if sys.platform != "win32":
    sys.exit("Shakudokei runs on Windows only.")

import ctypes

if sys.version_info < (3, 12):
    ctypes.windll.user32.MessageBoxW(None, "Python 3.12 以降が必要です。 / Shakudokei needs Python 3.12 or later.\n\nhttps://www.python.org/downloads/",
                                     "Shakudokei", 0x10)
    sys.exit(1)
try:
    os.chdir(os.path.expanduser("~"))
except OSError:
    pass

import datetime as dt
import json
import math
import queue
import re
import shutil
import subprocess
import tempfile
import threading
import time
import traceback
import unicodedata
import webbrowser
from ctypes import wintypes
from pathlib import Path

APP = "Shakudokei"
VERSION = "1.0.0"
LANGUAGES = {"ja": "日本語", "en": "English"}
HOME = Path.home()
DATA_DIR = HOME / ".shakudokei"
CONFIG_FILE = DATA_DIR / "config.json"
MANUAL_FILE = DATA_DIR / "manual.json"
CLAUDE_FILE = DATA_DIR / "claude.json"
AGY_FILE = DATA_DIR / "antigravity.json"
KEY_FILE = DATA_DIR / "sakana.key"
REST_FILE = DATA_DIR / "sakana.json"
LOG_FILE = DATA_DIR / "error.log"
LOG_MAX = 200_000
TEMP_PREFIX, AGY_TEMP, CLAUDE_TEMP = "shakudokei-codex-", "shakudokei-agy-", "shakudokei-claude-"
CLAUDE_NAMES = r"claude\.json(\.\d+)?(\.tmp)?"  # claude.json と、書いている途中の名前
OWN_FILES = {"antigravity": r"antigravity\.json(\.tmp)?", "sakana": r"sakana\.(key|json)(\.tmp)?"}  # オフにしたら消すもの

MINUTE, HOUR, DAY = 60, 3600, 86400
H5, WEEK = 5 * HOUR, 7 * DAY
CODEX_EVERY, CODEX_GAP = 5 * MINUTE, MINUTE  # 聞く間隔と、使ったあとに聞くときの最短の間隔
CODEX_WAIT = 20  # 答えを待つ秒数
CLAUDE_EVERY, CLAUDE_WAIT, CLAUDE_END = 5 * MINUTE, 20, 2 * MINUTE  # ターミナル版の Claude Code に聞く間隔 / 「確認中」と出す秒数 / 終わらないときに止めるまでの秒数
AGY_WAIT, AGY_QUIET, AGY_GAP, AGY_HERE, AGY_DAY = 60, MINUTE, 5 * MINUTE, 5 * MINUTE, 40  # agy: 答えを待つ秒数 / 会話が静かになってからの秒数 / 最短の間隔 / PC を触ってからの秒数 / 1日の回数
SAKANA_EVERY, SAKANA_GAP, SAKANA_REST, SAKANA_WAIT = 10 * MINUTE, MINUTE, 30 * MINUTE, 20  # 聞く間隔 / 「今すぐ更新」の最短の間隔 / 多すぎると言われたあとの休み / 答えを待つ秒数
CLAUDE_MIN = (2, 1, 287)  # これより古いターミナル版には聞かない。/usage を知らない版は、それを AI への質問として送ってしまう
RELOAD = "/reload-plugins"  # 開いているセッションに mod を読み込ませる、Claude Code のコマンド

SERVICES = {"claude": "Claude", "codex": "Codex", "antigravity": "Antigravity", "gemini": "Gemini", "chatgpt": "ChatGPT", "sakana": "Sakana AI"}
HAND = ("antigravity", "gemini", "chatgpt", "sakana")  # 手入力の欄にできるサービス
AUTO = ("claude", "codex", "antigravity", "sakana")  # 最初の窓と設定で「自動で表示」に並べるもの。残りは設定の「手で入力」だけに出す
WINDOWS = {"five_hour": H5, "weekly": WEEK, "other": 0}  # 手入力できる枠。0 は長さが決まっていない枠
MOD_DIR = ("skills", "shakudokei-link")  # Claude のフォルダーの中で、mod を置く場所
PAGES = {"claude": "https://claude.ai/settings/usage", "gemini": "https://gemini.google.com/usage", "sakana": "https://console.sakana.ai/"}
AGY_PAGE, KEY_PAGE = "https://antigravity.google/docs/getting-started/?tab=cli", "https://console.sakana.ai/api-keys"  # agy の入れ方 / API キーを作るところ


# ---------------------------------------------------------------- Windows
class RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long), ("right", ctypes.c_long), ("bottom", ctypes.c_long)]

    def box(self):
        return self.left, self.top, self.right, self.bottom


class APPBARDATA(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("hWnd", wintypes.HWND), ("uCallbackMessage", wintypes.UINT),
                ("uEdge", wintypes.UINT), ("rc", RECT), ("lParam", wintypes.LPARAM)]


class BLOB(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("data", ctypes.c_void_p)]


user32, shell32, kernel32 = (ctypes.WinDLL(name, use_last_error=True) for name in ("user32", "shell32", "kernel32"))
for _func, _result, *_args in (
        (user32.GetForegroundWindow, wintypes.HWND), (user32.SetForegroundWindow, wintypes.BOOL, wintypes.HWND),
        (user32.GetParent, wintypes.HWND, wintypes.HWND), (user32.FindWindowW, wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR),
        (user32.GetWindowRect, wintypes.BOOL, wintypes.HWND, ctypes.POINTER(RECT)), (user32.IsWindowVisible, wintypes.BOOL, wintypes.HWND),
        (user32.IsIconic, wintypes.BOOL, wintypes.HWND), (user32.GetClassNameW, ctypes.c_int, wintypes.HWND, wintypes.LPWSTR, ctypes.c_int),
        (user32.SetWindowPos, wintypes.BOOL, wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.UINT),
        (user32.MessageBoxW, ctypes.c_int, wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.UINT),
        (shell32.SHAppBarMessage, ctypes.c_size_t, wintypes.DWORD, ctypes.POINTER(APPBARDATA)),
        (kernel32.CreateMutexW, wintypes.HANDLE, ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR),
        (kernel32.CreateEventW, wintypes.HANDLE, ctypes.c_void_p, wintypes.BOOL, wintypes.BOOL, wintypes.LPCWSTR),
        (kernel32.SetEvent, wintypes.BOOL, wintypes.HANDLE), (kernel32.WaitForSingleObject, wintypes.DWORD, wintypes.HANDLE, wintypes.DWORD),
        (kernel32.GetSystemDirectoryW, wintypes.UINT, wintypes.LPWSTR, wintypes.UINT), (kernel32.GetTickCount, wintypes.DWORD),
        (user32.GetLastInputInfo, wintypes.BOOL, ctypes.c_void_p), (kernel32.LocalFree, ctypes.c_void_p, ctypes.c_void_p)):
    _func.restype, _func.argtypes = _result, _args


def system32(name):
    """Windows 付属のプログラムの場所。名前だけで起動すると、別の場所にある同名のものが動くことがある"""
    buf = ctypes.create_unicode_buffer(260)
    kernel32.GetSystemDirectoryW(buf, 260)
    return os.path.join(buf.value, name)


def idle():
    """最後にキーボードかマウスを使ってからの秒数。何を押したかは分からない"""
    info = (wintypes.DWORD * 2)(8, 0)
    return ((kernel32.GetTickCount() - info[1]) & 0xFFFFFFFF) / 1000 if user32.GetLastInputInfo(info) else math.inf


def dpapi(data, lock):
    """Windows の暗号化 (DPAPI)。同じ Windows ユーザーだけが元に戻せる。できなければ OSError"""
    crypt32 = ctypes.WinDLL("crypt32", use_last_error=True)
    buf, out = ctypes.create_string_buffer(data, len(data)), BLOB()
    given = BLOB(len(data), ctypes.addressof(buf))
    if not (crypt32.CryptProtectData if lock else crypt32.CryptUnprotectData)(ctypes.byref(given), None, None, None, None, 1, ctypes.byref(out)):  # 1: 画面を出さない
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        return ctypes.string_at(out.data, out.size)
    finally:
        kernel32.LocalFree(out.data)


# ---------------------------------------------------------------- 言葉
def windows_language():
    """Windows の表示言語が日本語なら ja、ほかは en"""
    return "ja" if kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x11 else "en"


_lang = windows_language()


def set_language(choice):
    """choice は設定の language: "auto" / "ja" / "en" """
    global _lang
    _lang = choice if choice in LANGUAGES else windows_language()


def L(ja, en):
    """画面に出す言葉。いま選ばれている言語のほうを返す。切り替えたらすぐ変わるように、出すたびに呼ぶ"""
    return ja if _lang == "ja" else en


def many(n, word):
    """英語の数: 1 day / 2 days"""
    return f"{n} {word}{'' if n == 1 else 's'}"


# ---------------------------------------------------------------- 画面の端
class AppBar:
    """画面の端を、タスクバーと同じ仕組みで確保する"""
    NEW, REMOVE, QUERYPOS, SETPOS = 0, 1, 2, 3
    LEFT, RIGHT = 0, 2

    def __init__(self, hwnd):
        self.hwnd, self.on = hwnd, False

    def _data(self):
        data = APPBARDATA()
        data.cbSize, data.hWnd = ctypes.sizeof(APPBARDATA), self.hwnd
        return data

    def place(self, width, edge):
        """画面の端を width ピクセル確保し、その場所を返す (x, y, 幅, 高さ)"""
        left = edge == "left"
        sw, sh = user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
        data = self._data()
        if not self.on:
            data.uCallbackMessage = 0x0400 + 77
            shell32.SHAppBarMessage(self.NEW, ctypes.byref(data))
            self.on = True
        data.uEdge = self.LEFT if left else self.RIGHT
        data.rc = RECT(0, 0, width, sh) if left else RECT(sw - width, 0, sw, sh)
        shell32.SHAppBarMessage(self.QUERYPOS, ctypes.byref(data))
        if left:
            data.rc.right = data.rc.left + width
        else:
            data.rc.left = data.rc.right - width
        shell32.SHAppBarMessage(self.SETPOS, ctypes.byref(data))
        r = data.rc
        return r.left, r.top, r.right - r.left, r.bottom - r.top

    def remove(self):
        if self.on:
            shell32.SHAppBarMessage(self.REMOVE, ctypes.byref(self._data()))
            self.on = False


def display_now():
    """画面の大きさと、タスクバーの窓と場所。どれかが変わったら、パネルを置き直す"""
    tray, r, data = user32.FindWindowW("Shell_TrayWnd", None), RECT(), APPBARDATA()
    data.cbSize = ctypes.sizeof(APPBARDATA)
    if tray and not shell32.SHAppBarMessage(4, ctypes.byref(data)) & 1:  # 自動で隠れるタスクバーは、出入りのたびに動くので見ない
        user32.GetWindowRect(tray, ctypes.byref(r))
    return user32.GetSystemMetrics(0), user32.GetSystemMetrics(1), tray, r.box()


def fills_screen(hwnd):
    """画面いっぱいに出ている窓か（デスクトップは除く）"""
    if not hwnd or not user32.IsWindowVisible(hwnd) or user32.IsIconic(hwnd):
        return False
    name, r = ctypes.create_unicode_buffer(64), RECT()
    user32.GetClassNameW(hwnd, name, 64)
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    return name.value not in ("Progman", "WorkerW") and r.left <= 0 and r.top <= 0 \
        and r.right >= user32.GetSystemMetrics(0) and r.bottom >= user32.GetSystemMetrics(1)


# ---------------------------------------------------------------- エラーの記録
def mask(text):
    """記録や知らせに、ユーザー名やフォルダーの構成を残さない。ホームは ~ にし、途中のフォルダーは省く"""
    sep = r"[\\/]+"
    home = sep.join(re.escape(p) for p in re.split(sep, str(HOME)) if p)
    text = re.sub(home + r"(?!\w)", "~", text, flags=re.I)
    name = r"[^\\/:*?\"'<>|\r\n]"
    text = re.sub(rf"\b[A-Za-z]:{sep}Users{sep}(?:{name}+(?={sep})|[^\\/:*?\"'<>|\s]+)", "~", text, flags=re.I)  # 短い名前 (NAME~1) など
    text = re.sub(rf"~{sep}(?:{name}+{sep})+", lambda m: "~\\…\\", text)
    return re.sub(rf"(?:\b[A-Za-z]:{sep}|(?<![\w~.:\\/])[\\/]{{2,}}(?=\w))(?:{name}+{sep})*", lambda m: "…\\", text)


_sealed = False  # 「すべて消して終了」のあとは、何も書かない


def log_error(text):
    """error.log に残す。同じ内容は1回だけ。大きくなったら古いほうを捨てる"""
    if _sealed:
        return
    text = mask(text.strip())[-8000:]
    try:
        old = LOG_FILE.read_text(encoding="utf-8", errors="replace") if LOG_FILE.exists() else ""
        if text in old:
            return
        old += f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} ({APP} {VERSION}, Python {sys.version.split()[0]}, {os.path.basename(sys.executable)})\n{text}\n"
        data = old.encode("utf-8")
        if len(data) > LOG_MAX:
            old = data[-LOG_MAX // 2:].decode("utf-8", "ignore")
            old = old[old.find("\n--- ") + 1:]
        write_file(LOG_FILE, old)
    except OSError:
        pass


def alert(text):
    """画面の部品 (tkinter) が無くても出せる知らせ"""
    user32.MessageBoxW(None, text, APP, 0x10 | 0x40000)


# ---------------------------------------------------------------- ファイル
def write_file(path, text):
    """別の名前で書いてから置き換える。途中で止まっても、前のファイルが残る"""
    if _sealed:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
    for left in (3, 2, 1, 0):
        try:
            return os.replace(tmp, path)
        except PermissionError:  # ほかのプログラムが読んでいる間は置き換えられない
            if not left:
                raise
            time.sleep(0.05)


def save_json(path, data):
    write_file(path, json.dumps(data, ensure_ascii=False, indent=2))


def load_json(path):
    """(中身, 読めたか)。中身は必ず辞書。壊れていたら名前に .bad を付けて残す。使用中などで開けないままなら OSError"""
    for left in range(10, -1, -1):
        try:
            try:
                data = json.loads(path.read_text(encoding="utf-8-sig"))
                if isinstance(data, dict):
                    return data, True
            except FileNotFoundError:
                return {}, True
            except (ValueError, RecursionError):
                pass
            os.replace(path, path.with_name(path.name + ".bad"))
            return {}, False
        except OSError:
            if not left:
                raise
            time.sleep(0.2)


def number(v, low=-math.inf, high=math.inf):
    """low 以上 high 以下のふつうの数なら、そのまま返す。文字、真偽、無限大などは None"""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    try:
        return v if math.isfinite(v) and low <= v <= high else None
    except OverflowError:
        return None


def stamp(v):
    """日時を秒にする。数か、ISO 形式の文字を読む。ありえない日時や読めないものは 0"""
    if isinstance(v, str):
        try:
            v = dt.datetime.fromisoformat(v.strip()).timestamp()
        except (ValueError, OverflowError, OSError):
            return 0
    v = number(v)
    if v and v > 1e12:  # ミリ秒
        v /= 1000
    return int(v) if v and 946_684_800 <= v <= 4_102_444_800 else 0  # 2000年から2100年まで


def _names(v, known):
    return list(dict.fromkeys(x for x in v if isinstance(x, str) and x in known)) if isinstance(v, list) else None


def _path(v):
    return v if isinstance(v, str) and len(v) < 1000 and "\0" not in v and (not v or os.path.isabs(v)) else None


def _flag(v):
    return v if isinstance(v, bool) else None


# 名前: (最初の値, 正しい値ならその値を返し、違えば None を返す関数)
CONFIG = {
    "claude": (False, _flag),        # サービスを使うか
    "codex": (False, _flag),
    "antigravity": (False, _flag),   # この2つは、自動で表示するか。手入力の欄にするなら hand のほうに入れる
    "sakana": (False, _flag),
    "hand": ([], lambda v: _names(v, HAND)),
    "claude_dir": ("", _path),       # Claude のフォルダー。空なら自動
    "codex_path": ("", _path),       # Codex の場所。空なら自動
    "agy_path": ("", _path),         # agy.exe の場所。空なら自動
    "mod_dirs": ([], lambda v: [p for p in v if _path(p) and Path(p).parts[-2:] == MOD_DIR] if isinstance(v, list) else None),  # mod を置いた場所
    "language": ("auto", lambda v: v if v in ("auto", *LANGUAGES) else None),
    "width": (120, lambda v: v if isinstance(v, int) and number(v, 110, 400) else None),  # 論理ピクセル
    "edge": ("right", lambda v: v if v in ("left", "right") else None),
    "on_top": (False, _flag),        # いつもほかの画面より手前に出す
    "order": ([], lambda v: _names(v, SERVICES)),  # 欄の並び順。空なら最初の並び
}


def clean_config(raw):
    cfg = {}
    for key, (default, check) in CONFIG.items():
        value = check(raw[key]) if key in raw else None
        cfg[key] = json.loads(json.dumps(default)) if value is None else value
    cfg["hand"] = [k for k in cfg["hand"] if not cfg.get(k)]
    return cfg


def clean_manual(raw):
    out = {}
    for key in ("claude", *HAND):
        rec = raw.get(key)
        if not isinstance(rec, dict):
            continue
        new = {"at": stamp(rec.get("at")), "memo": rec["memo"][:120] if isinstance(rec.get("memo"), str) else ""}
        for win in WINDOWS:
            w = rec.get(win)
            if isinstance(w, dict) and number(w.get("used"), 0, 100) is not None:
                new[win] = {"used": w["used"], "reset": stamp(w.get("reset")), "at": stamp(w.get("at")) or new["at"]}
        out[key] = new
    return out


def delete(files):
    """ファイルを消す。使用中なら、1秒ほどやり直す。消せなかったものを返す"""
    for n in range(10):
        time.sleep(0.1 if n else 0)
        for p in files:
            try:
                p.unlink(missing_ok=True)
            except OSError:
                pass
        files = [p for p in files if p.exists()]
        if not files:
            break
    return files


def tidy(folder, names):
    """folder の中の、自分が書いたファイルだけを消す。空になったフォルダーも消す。
    返すのは "" すべて消えた / "other" ほかのファイルがあるので残した / "busy" 使用中で消せなかった"""
    left = delete([folder / (n + end) for n in names for end in ("", ".tmp")])
    for sub in sorted({(folder / name).parent for name in names} | {folder}, key=lambda p: -len(p.parts)):
        try:
            sub.rmdir()  # 空でないフォルダーは消えない
        except OSError:
            pass
    if not folder.exists():
        return ""
    return "other" if not left and any(p.is_file() for p in folder.rglob("*")) else "busy"


def tidy_temp(every=False):
    """前に残った作業用フォルダーを消す。名前の終わりは、tempfile.mkdtemp が付ける8文字。
    Claude Code は、前のパネルが起動したものがまだ動いていることがあるので、every でなければ、10分たったものだけ"""
    for p in Path(tempfile.gettempdir()).glob("shakudokei-*"):
        try:
            if re.fullmatch(rf"({TEMP_PREFIX}|{AGY_TEMP}|{CLAUDE_TEMP})[a-z0-9_]{{8}}", p.name) and p.is_dir() \
                    and (every or not p.name.startswith(CLAUDE_TEMP) or abs(time.time() - p.stat().st_mtime) > 10 * MINUTE):
                shutil.rmtree(p, ignore_errors=True)
        except OSError:
            pass


def drop(folder):
    """作業用フォルダーを消す。プログラムが終わった直後は、まだファイルがつかまれていることがある"""
    for _ in range(20):
        shutil.rmtree(folder, ignore_errors=True)
        if not os.path.exists(folder):
            break
        time.sleep(0.2)


def data_files(pattern):
    """~/.shakudokei の中の、名前が pattern に合うファイル"""
    return [p for p in DATA_DIR.glob("*") if re.fullmatch(pattern, p.name)]


def tidy_data():
    """~/.shakudokei の中の、このプログラムと mod が書いたものを消す。返すものは tidy と同じ"""
    return tidy(DATA_DIR, [p.name for p in data_files(rf"(config|manual)\.json(\.bad|\.tmp)?|{CLAUDE_NAMES}|{OWN_FILES["antigravity"]}|{OWN_FILES["sakana"]}|error\.log(\.tmp)?")])


# ---------------------------------------------------------------- 日時
def until(sec):
    m = max(1, int((sec - time.time()) // 60))
    d, h, m = m // 1440, m // 60 % 24, m % 60
    if d:
        return L(f"あと{d}日{h}時間", f"in {d}d {h}h")
    return L(f"あと{h}時間{m}分", f"in {h}h {m}m") if h else L(f"あと{m}分", f"in {m} min")


def ago(sec):
    s = time.time() - sec
    if not sec:
        return ""
    if s < 90:
        return L("たった今", "just now")
    m, h, d = round(s / MINUTE), round(s / HOUR), round(s / DAY)
    return L(f"{m}分前", f"{m} min ago") if s < HOUR else L(f"{h}時間前", f"{h}h ago") if s < DAY else L(f"{d}日前", f"{many(d, 'day')} ago")


def as_of(sec):
    age = ago(sec)
    return L(f"{age}の値", f"From {age}")


def when(sec, short=False):
    """今日は時刻、1週間以内は曜日、その先は日付。short はパネルの輪の下に出す短い形"""
    d = dt.datetime.fromtimestamp(sec)
    days, clock = (d.date() - dt.date.today()).days, f"{d:%H:%M}"
    weekday = L("月曜 火曜 水曜 木曜 金曜 土曜 日曜", "Mon Tue Wed Thu Fri Sat Sun").split()[d.weekday()]
    month = L("1 2 3 4 5 6 7 8 9 10 11 12", "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec").split()[d.month - 1]
    date = L(f"{month}/{d.day}", f"{month} {d.day}")
    if short:
        return clock if sec - time.time() < DAY else weekday if days < 7 else date
    if days == 0:
        return L(f"{clock}", f"at {clock}")
    day = L("明日", "tomorrow") if days == 1 else weekday if 0 < days < 7 else date
    return L(f"{day} {clock}", f"{day} at {clock}")


def parse_reset(text):
    """手で入力したリセット日時を秒にする。17:00 (次に来る17時)、12/30 07:00、2026-12-30 07:00 など。空なら 0。読めないか、今から離れすぎていれば ValueError"""
    text = unicodedata.normalize("NFKC", text).strip()
    if not text:
        return 0
    m = re.fullmatch(r"(?:(?:(\d{4})[-/年])?(\d{1,2})[-/月](\d{1,2})(?:日|(?=$|[T ]))[T ]*)?"
                     r"(?:(午前|午後)? ?(\d{1,2})(?::(\d{2})|時(?:(\d{1,2})分?)?|(?= ?[ap]m$)) ?([ap]m)?)?", text, re.I)
    if not m:
        raise ValueError
    year, month, day, half, hour, colon, minute, ampm = m.groups()
    now, hour, half = dt.datetime.now(), int(hour or 0), (half or ampm or "").lower()
    if half:
        if hour > 12:
            raise ValueError
        hour = hour % 12 + (12 if half in ("午後", "pm") else 0)
    clock = dt.time(hour, int(colon or minute or 0))
    if month:
        at = dt.datetime.combine(dt.date(int(year or now.year), int(month), int(day)), clock)
        if not year and at < now - dt.timedelta(days=30):  # 年を省いた 1/3 は、12月なら来年のこと
            at = at.replace(year=now.year + 1)
    else:
        at = dt.datetime.combine(now.date() + dt.timedelta(days=clock <= now.time()), clock)
    try:
        sec = int(at.timestamp())
    except (OverflowError, OSError):
        raise ValueError from None
    if not -365 * DAY <= sec - time.time() <= 2 * 365 * DAY:
        raise ValueError
    return sec


# ---------------------------------------------------------------- 枠
def limit(used, reset=0, window=0, group=""):
    """1つの枠。used は使用率 (%)、reset はリセットの時刻、window は枠の長さ (秒)。使用率が数でなければ None

    state  : "past" 記録のあとにリセットの時刻を過ぎた（今の使用率は分からない）/ "idle" まだ使っていない / "unknown" サービスが使用率を出さない / "" ふつう
    elapsed: 期間のうち過ぎた割合 (%)。分からなければ None"""
    used = number(used)
    if used is None:
        return None
    used, reset, now = max(0.0, min(100.0, float(used))), stamp(reset), time.time()
    elapsed, state = None, ""
    if reset and reset <= now:
        used, reset, state = None, 0, "past"
    elif reset and window:
        elapsed = max(0.0, min(1.0, 1 - (reset - now) / window)) * 100
    elif window and not used:  # 使い始めるまで、サービスはリセットの時刻を出さない
        elapsed, state = 0.0, "idle"
    return {"group": group, "used": used, "reset": reset, "window": window, "elapsed": elapsed, "state": state}


def rows_of(windows):
    out = []
    for w in windows:
        r = limit(w["used"], w["reset"], w["window"], w.get("group", ""))
        if not r and "bucket" in w:  # Antigravity は、分からない使用率を省いて返す。0 とは違う
            r = {**limit(0, w["reset"], w["window"], w["group"]), "used": None, "elapsed": None, "state": "unknown"}
        if r:
            out.append(r)
    return out


def hand_rows(rec):
    """手入力した枠。リセット日時が無くても、枠の長さより古い入力は使わない"""
    rows = []
    for key, window in WINDOWS.items():
        if w := (rec or {}).get(key):
            old = window and w["at"] + window <= time.time()
            r = limit(w["used"], w["reset"] or (w["at"] + window if old else 0), window)
            rows.append({**r, "at": w["at"], "hand": True})
    return rows


def window_name(sec):
    if sec == H5:
        return L("5時間", "5h")
    if sec == WEEK:
        return L("週", "Week")
    if not sec:
        return L("使用", "Usage")
    d, h, m = round(sec / DAY), round(sec / HOUR), round(sec / MINUTE)
    return L(f"{d}日", f"{d}d") if sec >= 2 * DAY else L(f"{h}時間", f"{h}h") if sec >= HOUR else L(f"{m}分", f"{m}m")


def is_full(r):
    return r["used"] is not None and r["used"] >= 99.5


def is_hot(r):
    """注意が要る枠: 時間の進みより速く使っているか、残りが少ない"""
    return r["used"] is not None and (r["used"] >= 80 or (r["elapsed"] is not None and r["used"] > r["elapsed"] + 5))


def pace(r):
    """使うペースを、ひとことで"""
    used, elapsed = r["used"], r["elapsed"]
    if used is None:
        return ""
    if is_full(r):
        return L("上限に達しました", "Limit reached")
    if elapsed is None:
        return L("残りわずかです", "Almost used up") if used >= 80 else ""
    if used < 0.5:
        return L("まだ使っていません", "Not used yet")
    if used > elapsed + 5:
        spent = r["window"] * elapsed / 100
        if elapsed >= 3:  # 始まってすぐは、見込みがぶれるので時刻は言わない
            full = when(time.time() + spent * (100 - used) / used)
            return L(f"このペースだと {full} ごろ上限", f"On track to hit the limit {full}")
        return L("ペースが速めです", "Using it fast so far")
    if used >= 80:
        left = round(100 - used)
        return L(f"残り{left}%ですが、このペースなら足ります", f"{left}% left, enough at this pace") if used <= elapsed else L(f"残り{left}%です", f"{left}% left")
    return L("余裕があります", "Plenty left") if used < elapsed - 5 else L("ちょうどよいペースです", "Right on pace")


# ---------------------------------------------------------------- 状態
BAD_CODES = {"unreadable", "signed_out", "refused", "no_answer", "slow", "failed", "empty", "agy_sign_in", "agy_old", "agy_failed",
             "key_refused", "key_limited", "sakana_changed", "sakana_busy", "sakana_offline"}  # 注意の色で出すもの
AGY_STOP = ("agy_sign_in", "agy_old", "agy_none")  # 人が「もう一度確認」を押すまで、agy を動かさないもの
AGY_STUCK = ("no_agy", "agy_cap", *AGY_STOP)  # 使っても更新されないもの
TYPE_CODES = ("no_folder", "unlinked", "hooks_off", "no_agy", "agy_none", "sakana_none", "sakana_changed")  # 手入力をすすめるもの
SAKANA_FINE = ("", "sakana_balance", "sakana_none")  # キーは使えていて、画面に出すものが決まるもの
KEY_CODES = ("no_key", "key_refused", "key_limited")  # キーを入れ直すと直るもの


def tilde(path):
    """画面に出す場所。ホームは ~ と書く"""
    path = str(path)
    home = str(HOME)
    return "~" + path[len(home):] if os.path.normcase(path + "\\").startswith(os.path.normcase(home + "\\")) else path


def by_hand():
    return L("欄をダブルクリックすると、数字を手で入力できます。", "Double-click the card to enter figures by hand.")


def explain(code, detail=""):
    """状態の (パネルに出す短い言葉, 詳しい説明)。設定にも同じ説明を出すので、欄の押し方は auto_card で足す"""
    again = L("「もう一度確認」を押してください", "press \"Check again\"")
    return {
        "": ("", ""),
        "loading": (L("確認中", "Checking"), L("数字を確認しています。", "Getting the figures.")),
        # Claude
        "no_folder": (L("未連携", "Not linked"),
                      L(f"Claude Code のフォルダー（{detail}）が見つかりません。自動で読めるのは Claude Code を使っている場合だけです。別の場所にあるときは、設定で選んでください。",
                        f"Claude Code was not found ({detail}). The figures can be read automatically only if you use Claude Code. If its folder is somewhere else, choose it in the settings.")),
        "unlinked": (L("未連携", "Not linked"),
                     L("Claude Code につながっていません。設定の「連携する」を押すと、自動で表示します。",
                       "Not linked to Claude Code. Press \"Link\" in the settings to read the figures automatically.")),
        "waiting": (L("新しいセッションで\n表示します", "Open a new\nClaude Code session"),
                    L(f"Claude Code で新しいセッションを開いてください。開いたままのセッションなら、{RELOAD} と入力しても同じです。\n出ないときは、そのセッションで一度やり取りするか、Claude Code を新しくしてください。",
                      f"Open a new Claude Code session. In one that is already open, you can type {RELOAD} instead.\nIf nothing appears, send one message in that session, or update Claude Code.")),
        "hooks_off": (L("手入力で", "Enter by hand"),
                      L("この PC では Claude Code のフックがオフになっているため、自動では読めません。",
                        "Hooks are switched off for Claude Code on this PC, so the figures cannot be read automatically.")),
        "unreadable": (L("読取エラー", "Read error"),
                       L("記録を読み取れませんでした。Claude Code を次に使うと、書き直されます。",
                         "The saved figures could not be read. They are written again the next time you use Claude Code.")),
        # Codex
        "no_codex": (L("未検出", "Not found"), L("Codex が見つかりません。設定で codex.exe か codex.cmd を選べます。",
                                              "Codex was not found. You can choose codex.exe or codex.cmd in the settings.")),
        "signed_out": (L("要サインイン", "Sign in needed"), L("Codex を開いて、ChatGPT のアカウントでサインインしてください。このパネルからはサインインできません。",
                                                          "Open Codex and sign in there with your ChatGPT account. You cannot sign in from this panel.")),
        "refused": (L("エラー", "Error"), L(f"Codex からの返答: {detail}", f"Codex replied: {detail}")),
        "no_answer": (L("エラー", "Error"), L("Codex が答えずに終了しました。", "Codex closed without an answer.")),
        "slow": (L("エラー", "Error"), L(f"Codex が{CODEX_WAIT}秒以内に答えませんでした。", f"Codex did not answer within {CODEX_WAIT} seconds.")),
        "empty": (L("記録なし", "No data"), L("Codex の返答に使用量がありませんでした。", "The answer from Codex contained no usage figures.")),
        "failed": (L("エラー", "Error"), L(f"Codex から使用量を得られませんでした（{detail}）。", f"Could not get the figures from Codex ({detail}).")),
        # Antigravity
        "no_agy": (L("agy が必要", "Needs agy"),
                   L(f"Google の Antigravity CLI（agy）が見つかりません。デスクトップ版だけでは数字を取得できません。\n一度インストールしてサインインし、{again}。",
                     f"Google's Antigravity CLI (agy) was not found. The desktop app alone cannot give the figures.\nInstall it once, sign in, then {again}.")),
        "agy_waiting": (L("使うと表示", "Shown after use"),
                        L(f"Antigravity を次に使ったあと、数字を確認します。すぐに確認するときは、{again}。", f"The figures are read after you next use Antigravity. To read them now, {again}.")),
        "agy_sign_in": (L("要サインイン", "Sign in needed"),
                        L(f"PowerShell で agy を一度動かしてサインインし、{again}。このパネルからはサインインできません。",
                          f"Open PowerShell, run agy once and sign in, then {again}. You cannot sign in from this panel.")),
        "agy_old": (L("agy の更新", "Update agy"),
                    L(f"agy 1.5.22 以降が必要です。PowerShell で agy update を実行し、{again}。", f"agy 1.5.22 or later is needed. Run agy update in PowerShell, then {again}.")),
        "agy_none": (L("数字なし", "No figures"), L("この種類のアカウントでは、使用率が提供されません。", "Antigravity gives no percentages for this kind of account.")),
        "agy_failed": (L("更新できず", "Not updated"),
                       L("agy から使用量を得られませんでした。次に使ったあと、もう一度確認します。\n続くときは、PowerShell で agy を動かして、サインインできているか確かめてください。",
                         "agy gave no figures. It is asked again after your next use.\nIf this goes on, run agy in PowerShell and see whether you are signed in.")),
        "agy_cap": (L("続きは明日", "Again tomorrow"), L(f"今日はもう{AGY_DAY}回確認しました。続きは明日です。", f"The figures were read {AGY_DAY} times today. The next reading is tomorrow.")),
        # Sakana AI
        "no_key": (L("キーが必要", "Needs a key"), L("保存した API キーがありません。", "There is no saved API key.")),
        "key_refused": (L("キーを確認", "Check the key"), L("この API キーは使えません。新しいキーを入れてください。", "This API key was not accepted. Enter a new one.")),
        "key_limited": (L("キーを確認", "Check the key"), L("このキーでは使用量を読めませんでした。別のキーを入れてください。", "This key could not read the usage. Enter another one.")),
        "sakana_changed": (L("手入力で", "Enter by hand"), L("Sakana AI の取得先が変わったようです。", "The source at Sakana AI seems to have changed.")),
        "sakana_busy": (L("30分休み", "30 min pause"), L("問い合わせが多すぎると言われました。30分たってから、もう一度確認します。", "Sakana AI says it was asked too often. It is asked again after 30 minutes.")),
        "sakana_offline": (L("接続できず", "No connection"), L("Sakana AI に接続できませんでした。", "Could not reach Sakana AI.")),
        "sakana_balance": (L(f"残高 {detail}", f"Balance {detail}"), L(f"従量課金です。残高は {detail} です。上限の割合はありません。", f"Pay as you go. The balance is {detail}. There is no limit percentage.")),
        "sakana_none": (L("数字なし", "No figures"), L("Sakana AI の返答に、使用率がありませんでした。契約によっては提供されません。", "The answer from Sakana AI has no percentages. Some plans do not report them.")),
    }[code]


closing = threading.Event()  # 終了するときは、答えを待たずに片づける


def table(v):
    """辞書でなければ空の辞書。Codex や Claude Code の新しい版で、項目の形が変わっても止まらないようにする"""
    return v if isinstance(v, dict) else {}


# ---------------------------------------------------------------- Claude
# Claude Code の mod（プラグイン）。使用率は、応答のたびに公式の session.measure イベントで届く。
# デスクトップ版では、開いた直後と5分おきに、アプリ自身の使用量の道具 (get_usage。公式の説明は無い) にも聞く
MOD_FILES = {
    ".claude-plugin/plugin.json": """{
  "name": "shakudokei-link",
  "version": "%s",
  "description": "Writes your plan's 5-hour and weekly usage (percent and reset time only) to ~/.shakudokei/claude.json for Shakudokei"
}
""" % VERSION,
    "hooks/hooks.json": """{ "modules": ["./register.js"] }
""",
    "hooks/register.js": r"""// Shakudokei: saves the plan's 5-hour and weekly limits (percent used and reset time) to ~/.shakudokei/claude.json.
// It reads no conversation and no sign-in data, and it does not use the network itself.
// Every function that takes $ stands at the top level: Claude Code refuses a mod that passes $ to an inner one.
const HOURS_5 = 5 * 3600_000
const TRIES = [1500, 3500, 10_000] // 1.5, 5 and 15 seconds after the start: the desktop app's tools connect a little later
const EVERY = 5 * 60_000
const RARE = 30 * 60_000
const FRESH = 4 * 60_000
let timer
let round = 0 // counts the starts, so that a try that is still under way when the session starts again does not go on beside the new one
let known = false // the tool has given an answer in this session

async function file($) {
  const home = (await $.env.get('USERPROFILE')) ?? (await $.env.get('HOME'))
  if (!home) return ''
  const out = `${home.replaceAll('\\', '/')}/.shakudokei/claude.json`
  return (await $.fs.exists(out)) ? out : '' // no file: disconnected in Shakudokei while this session was open
}

// When the figures in the file were read, in milliseconds. 0: there are none
async function written($, out) {
  try {
    return Number(JSON.parse(await $.fs.read(out)).written_at) * 1000 || 0
  } catch {
    return 0
  }
}

// since: for figures of an unknown age, the earliest time they can be from
async function save($, limits, since) {
  const rate_limits = {}
  for (const w of limits) {
    if (w.kind === 'five_hour' || w.kind === 'seven_day') {
      rate_limits[w.kind] = { used_percentage: w.percentUsed, resets_at: w.resetsAt }
    }
  }
  if (Object.keys(rate_limits).length === 0) return // no reading: keep the previous one
  const out = await file($)
  if (!out) return

  // Write beside the file, then swap, so that the panel never reads half a file.
  // The swap fails while the panel is reading, so try a few times.
  const now = await $.clock.now()
  const tmp = `${out}.${now}.tmp`
  const written_at = Math.floor((since ?? now) / 1000)
  await $.fs.write(tmp, JSON.stringify({ written_at, ...(since && { early: true }), rate_limits }))
  for (let i = 0; i < 4; i++) {
    try {
      if (!(await $.fs.exists(out))) break // disconnected just now
      return await $.fs.rename(tmp, out)
    } catch {
      await $.clock.sleep(50)
    }
  }
  await $.fs.remove(tmp)
}

// Asks the desktop app's own usage tool. It is not documented, so anything unexpected counts as 'none'.
// Returns 'saved', 'fresh' (no need to ask), 'later' (the app could not read the limits now) or 'none'
async function ask($) {
  const out = await file($)
  if (!out || Math.abs((await $.clock.now()) - (await written($, out))) < FRESH) return 'fresh' // several open sessions need not all ask
  try {
    const { content } = await $.mcp.call('ccd_session_mgmt', 'get_usage', {})
    const { status, windows } = JSON.parse(content[0].text).plan
    if (status === 'unavailable') {
      known = true
      return 'later'
    }
    const rows = windows.filter(w => typeof w.label === 'string' && typeof w.percentUsed === 'number')
    const weekly = rows.filter(w => /^week/i.test(w.label))
    const five = rows.find(w => /^5\W?h/i.test(w.label))
    const week = weekly.find(w => /all models/i.test(w.label)) ?? weekly.find(w => !w.label.includes('·')) // the others are for one model
    if (!five && !week) return 'none'
    await save($, [five && { ...five, kind: 'five_hour' }, week && { ...week, kind: 'seven_day' }].filter(Boolean))
    known = true
    return 'saved'
  } catch {
    return 'none'
  }
}

// What the last answer of this session reported. Its age is unknown, but a 5-hour window that is still open
// cannot have figures from before it began. Used only when the file has nothing from this window
async function recall($) {
  const { rateLimits } = await $.session.usage()
  const reset = Date.parse(rateLimits.find(w => w.kind === 'five_hour')?.resetsAt)
  const began = Math.floor((reset - HOURS_5) / 1000) * 1000 // whole seconds, as in the file
  const out = await file($)
  if (out && reset > (await $.clock.now()) && (await written($, out)) < began) await save($, rateLimits, began)
}

// Try n of round me. misses: how often in a row the tool gave no usable answer
async function step($, me, n, misses) {
  const got = await ask($).catch(() => 'none')
  const empty = got === 'none' || got === 'later'
  if (empty) await recall($).catch(() => {})
  if (me !== round) return
  if (got !== 'fresh') misses = got === 'none' ? misses + 1 : 0
  if (empty && n + 1 < TRIES.length) return soon($, me, n + 1, misses, TRIES[n + 1])
  if (!known && misses >= 2 * TRIES.length) return // no such tool here, as in the terminal
  const wait = known && misses >= 3 ? RARE : EVERY
  soon($, me, TRIES.length, misses, wait + Math.floor(Math.random() * 30_000)) // not all sessions at the same moment
}

function soon($, me, n, misses, ms) {
  timer = $.clock.after(ms, () => step($, me, n, misses).catch(() => {}))
}

export const register = on => {
  on('session.start', async ($, e, next) => {
    const result = await next(e)
    try {
      timer?.cancel()
      soon($, ++round, 0, 0, TRIES[0])
    } catch {
      // The figures come with the next answer.
    }
    return result
  })
  on('session.measure', async ($, e, next) => {
    const result = await next(e)
    try {
      await save($, e.rateLimits)
    } catch {
      // The panel keeps showing the previous reading.
    }
    return result
  })
}
""",
}


def claude_dir(cfg):
    return Path(cfg["claude_dir"] or os.environ.get("CLAUDE_CONFIG_DIR") or HOME / ".claude")


def mod_dir(cfg):
    return claude_dir(cfg).joinpath(*MOD_DIR)


def linked(cfg):
    return (mod_dir(cfg) / "hooks" / "register.js").is_file()


def hooks_off(cfg):
    """Claude Code の設定でフックが止められているか。ほかの項目は使わない"""
    try:
        return json.loads((claude_dir(cfg) / "settings.json").read_text(encoding="utf-8-sig")).get("disableAllHooks") is True
    except (OSError, ValueError, AttributeError, RecursionError):
        return False


def link_claude(cfg):
    """mod を置く。返すのは "" か explain() の状態。Claude のフォルダーが無ければ、何も作らない"""
    if not claude_dir(cfg).is_dir():
        return "no_folder"
    folder = mod_dir(cfg)
    if str(folder) not in cfg["mod_dirs"]:
        cfg["mod_dirs"].append(str(folder))
    for name, text in MOD_FILES.items():
        write_file(folder / name, text)
    if not CLAUDE_FILE.exists():  # mod は、このファイルがある間だけ書く
        save_json(CLAUDE_FILE, {})
    return "hooks_off" if hooks_off(cfg) else ""


def unlink_claude(cfg):
    """mod と claude.json を消す。残ったものを {場所: 理由} で返す。理由は tidy と同じ"""
    try:  # 設定が壊れたあとは、mod を置いた場所が .bad のほうにだけ残っている
        text = CONFIG_FILE.with_name("config.json.bad").read_text(encoding="utf-8", errors="replace")
    except OSError:
        text = ""
    old = [p.replace("\\\\", "\\") for p in re.findall(rf'"([^"\n]*{MOD_DIR[-1]})"', text)]
    places = dict.fromkeys([*cfg["mod_dirs"], *CONFIG["mod_dirs"][1](old), str(mod_dir(cfg))])
    left = {p: why for p in places if (why := tidy(Path(p), MOD_FILES))}
    cfg["mod_dirs"] = [p for p, why in left.items() if why == "busy"]  # 消せなかった場所は覚えておき、あとでやり直せるようにする
    return left | {str(p): "busy" for p in delete(data_files(CLAUDE_NAMES))}


def renew_mod(cfg):
    """置いてある mod が古い版なら、今の版に書き換える"""
    folder = mod_dir(cfg)
    if linked(cfg):
        for name, text in MOD_FILES.items():
            if not (folder / name).is_file() or (folder / name).read_text(encoding="utf-8", errors="replace") != text:
                write_file(folder / name, text)


def read_claude(cfg):
    """mod かターミナル版から得た記録を読む。{"windows", "at", "code", "detail"}。early は、at より新しいことしか分からない値"""
    try:
        data = json.loads(CLAUDE_FILE.read_text(encoding="utf-8-sig"))
        limits, at = data.get("rate_limits") or {}, stamp(data.get("written_at"))
        windows = []
        for key, window in (("five_hour", H5), ("seven_day", WEEK)):
            if w := limits.get(key):
                windows.append({"used": w.get("used_percentage"), "reset": stamp(w.get("resets_at")), "window": window})
        if rows_of(windows):
            return {"windows": windows, "at": at, "code": "", "early": data.get("early") is True}
        if limits:
            return {"code": "unreadable"}
    except FileNotFoundError:
        pass
    except PermissionError:  # ちょうど書き換えている
        return {"code": "loading"}
    except (OSError, ValueError, AttributeError, TypeError, RecursionError):
        return {"code": "unreadable"}
    if not claude_dir(cfg).is_dir():
        return {"code": "no_folder", "detail": tilde(claude_dir(cfg))}
    return {"code": "unlinked" if not linked(cfg) or not CLAUDE_FILE.exists() else "hooks_off" if hooks_off(cfg) else "waiting"}


def find_claude():
    """ターミナル版の claude.exe。無ければ None。デスクトップ版が自分用に持つものと、アプリを開いてしまう WindowsApps のものは使わない"""
    npm = Path("node_modules", "@anthropic-ai", "claude-code", "bin")
    folders = [HOME / ".local" / "bin"]
    for p in os.environ.get("PATH", "").split(os.pathsep):
        if os.path.isabs(p):
            folders += [Path(p), Path(p) / npm]
    folders += [Path(os.environ.get("LOCALAPPDATA") or HOME / "AppData" / "Local") / "Microsoft" / "WinGet" / "Links",
                Path(os.environ.get("APPDATA") or HOME / "AppData" / "Roaming") / "npm" / npm]
    for exe in (folder / "claude.exe" for folder in folders):
        try:
            if exe.is_file() and not any(re.search(r"\\(WindowsApps|Claude-Data|AnthropicClaude|Claude\\claude-code)\\", str(p), re.I) for p in (exe, exe.resolve())):
                return exe
        except OSError:
            pass
    return None


_claude_new = {}  # 版を確かめた claude.exe {(場所, 更新時刻): 使える版か}


def ask_claude(exe, folder=""):
    """ターミナル版に使用量だけを聞く。モデルは呼ばれない。返すのは、claude.json と同じ形の枠 / None 今は聞けない / False サインインしていないか、古い版

    Claude Code は、このときサインインを更新していることがある。途中で止めると、サインインし直しになりうるので、2分たつまで止めない。
    パネルを終了しても困らないよう、答えは (パイプではなく) 閉じると消える一時ファイルに書かせる"""
    env = {k: v for k, v in os.environ.items() if k.upper() not in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")
           and (not k.upper().startswith("CLAUDE") or k.upper() in ("CLAUDE_CONFIG_DIR", "CLAUDE_CODE_GIT_BASH_PATH", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC"))}
    work = tempfile.mkdtemp(prefix=CLAUDE_TEMP)  # Claude Code が一時フォルダーに残すものを、まとめて消せるようにする
    env |= {"DISABLE_AUTOUPDATER": "1", "DISABLE_TELEMETRY": "1", "TEMP": work, "TMP": work} | ({"CLAUDE_CONFIG_DIR": folder} if folder else {})

    def say(*args):
        with tempfile.TemporaryFile(prefix=CLAUDE_TEMP) as out:
            p = subprocess.Popen([str(exe), *args], stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.DEVNULL,
                                 cwd=HOME, env=env, creationflags=subprocess.CREATE_NO_WINDOW)
            try:
                p.wait(CLAUDE_END)
            except subprocess.TimeoutExpired:
                p.kill()
                return b""
            out.seek(0)
            return out.read()

    try:
        this = str(exe), exe.stat().st_mtime_ns
        if this not in _claude_new:
            v = re.match(rb"(\d+)\.(\d+)\.(\d+)", say("--version"))
            if not v:
                return None
            _claude_new[this] = tuple(map(int, v.groups())) >= CLAUDE_MIN
        if not _claude_new[this]:
            return False
        if closing.is_set():
            return None
        # --safe-mode は、その人のフックやプラグインを動かさないため。知らない指定があると何も答えずに終わるので、そのときは None になる
        said = say("-p", "/usage", "--output-format", "stream-json", "--verbose", "--no-session-persistence", "--strict-mcp-config", "--tools", "", "--safe-mode")
        return claude_limits(said) if b'"type"' in said else None
    finally:
        drop(work)


def claude_limits(said):
    """ターミナル版の返答から枠を取り出す。返すものは ask_claude と同じ。usage_report は試験的な項目なので、形が変わっても止まらないようにする"""
    for line in said.splitlines():
        try:
            o = table(json.loads(line))
        except (ValueError, RecursionError):
            continue
        if o.get("type") == "assistant" and "usage_report" in o:
            rows = table(table(o["usage_report"]).get("rate_limits")).get("limits")
            names = {"session": "five_hour", "weekly_all": "seven_day"}
            return {names[r["kind"]]: {"used_percentage": r["percent"], "resets_at": stamp(r.get("resets_at"))} for r in map(table, rows if isinstance(rows, list) else ())
                    if r.get("kind") in ("session", "weekly_all") and number(r.get("percent")) is not None} or None
    return False


# ---------------------------------------------------------------- Codex
def codex_windows(snapshot, group=""):
    """使用量1件分から、枠を取り出す。Codex の返答と記録ファイルでは、項目の名前が違う"""
    out = []
    for key in ("primary", "secondary"):
        w = snapshot.get(key)
        if not isinstance(w, dict):
            continue
        used = number(w.get("usedPercent", w.get("used_percent")))
        minutes = number(w.get("windowDurationMins", w.get("window_minutes")), 0, 1_000_000) or 0
        if used is not None:
            out.append({"group": group, "used": used, "window": int(minutes * 60), "reset": stamp(w.get("resetsAt", w.get("resets_at"))),
                        "reset_in": number(w.get("resets_in_seconds"), 0)})
    return out


def codex_files():
    """直近8日の記録ファイルを、新しい順に [(更新時刻, 大きさ, 場所)] で返す。中は読まない"""
    base, files = Path(os.environ.get("CODEX_HOME") or HOME / ".codex") / "sessions", []
    for d in range(8):
        day = dt.date.today() - dt.timedelta(days=d)
        try:
            for p in base.joinpath(f"{day.year}", f"{day.month:02d}", f"{day.day:02d}").glob("*.jsonl"):
                st = p.stat()
                files.append((st.st_mtime_ns, st.st_size, p))
        except OSError:
            pass
    return sorted(files, reverse=True)


def last_codex_limit(path, size):
    """記録ファイルの中で最後の使用量を (時刻, 枠) で返す。無ければ None"""
    for tail in (1 << 20, 0):  # 長い会話では数十MBになるので、まず末尾だけを読む
        if tail and size <= tail:
            continue
        with open(path, "rb") as f:
            if tail:
                f.seek(-tail, os.SEEK_END)
            lines = f.read().split(b"\n")
        for line in reversed(lines):
            if b'"rate_limits"' not in line:
                continue
            try:
                entry = json.loads(line)
                limits = (entry.get("payload") or {}).get("rate_limits") or entry.get("rate_limits")
                if not isinstance(limits, dict) or limits.get("limit_id") not in (None, "codex"):
                    continue
                windows, at = codex_windows(limits), stamp(entry.get("timestamp"))
            except (ValueError, TypeError, AttributeError, RecursionError):
                continue
            for w in windows:
                if not w["reset"] and w["reset_in"] and at:
                    w["reset"] = at + int(w["reset_in"])
            if windows:
                return at, windows
    return None


def read_codex_log():
    """この PC の記録から、最後の使用量を (時刻, 枠) で返す。無ければ (0, [])"""
    best = (0, [])
    for n, (_, size, path) in enumerate(codex_files()):
        if best[1] and n >= 6:
            break
        try:
            got = last_codex_limit(path, size)
        except OSError:
            continue
        if got and got[0] > best[0]:
            best = got
    return best


def store_app(family):
    """Microsoft Store 形式で入っているアプリの場所。無ければ None"""
    try:
        count, size = ctypes.c_uint32(0), ctypes.c_uint32(0)
        kernel32.GetPackagesByPackageFamily(family, ctypes.byref(count), None, ctypes.byref(size), None)
        if not count.value:
            return None
        names, buf = (ctypes.c_wchar_p * count.value)(), ctypes.create_unicode_buffer(size.value)
        if kernel32.GetPackagesByPackageFamily(family, ctypes.byref(count), names, ctypes.byref(size), buf):
            return None
        size = ctypes.c_uint32(1024)
        path = ctypes.create_unicode_buffer(size.value)
        return None if kernel32.GetPackagePathByFullName(names[0], ctypes.byref(size), path) else Path(path.value)
    except (AttributeError, OSError):
        return None


def is_codex(path):
    return path.is_absolute() and path.name.lower().startswith("codex") and path.suffix.lower() in (".exe", ".cmd", ".bat") and path.is_file()


def find_codex(cfg):
    """Codex の場所。選んだ場所、アプリ版、PATH の順に探す。見つからなければ None"""
    found = [Path(cfg["codex_path"])] if cfg["codex_path"] else []
    if app := store_app("OpenAI.Codex_2p2nqsd0c76g0"):  # 更新のたびに場所が変わるので、毎回調べる
        found.append(app / "app" / "resources" / "codex.exe")
    folders = os.pathsep.join(p for p in os.environ.get("PATH", "").split(os.pathsep) if os.path.isabs(p))
    found += [Path(w) for name in ("codex.exe", "codex.cmd", "codex.bat") if (w := shutil.which(name, path=folders))]
    local = Path(os.environ.get("LOCALAPPDATA") or HOME / "AppData" / "Local")
    try:
        found += sorted((local / "OpenAI" / "Codex" / "bin").glob("*/codex.exe"), key=lambda p: -p.stat().st_mtime)
    except OSError:
        pass
    return next((p for p in found if is_codex(p)), None)


def ask_codex(exe, options):
    """Codex に使用量だけを聞く。返すのは返答（辞書）か、答えずに終了したら None。会話は始めない

    Codex は作業用のデータベースに会話の題名も書くので、毎回新しい一時フォルダーを使い、終わったらすぐ消す"""
    folder = tempfile.mkdtemp(prefix=TEMP_PREFIX)
    try:
        args = ["app-server", *options]
        if exe.suffix.lower() == ".exe":
            command = [str(exe), *args]
        else:  # cmd.exe は、全体をもう一度引用符で囲まないと、& や空白のある場所を読み違える。args は決まった言葉だけ
            command = f'"{system32("cmd.exe")}" /d /s /c ""{exe}" {" ".join(args)}"'
        p = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, cwd=folder,
                             env={**os.environ, "CODEX_SQLITE_HOME": folder}, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            return talk(p)
        finally:
            stop(p)
    finally:
        drop(folder)


def talk(p):
    """app-server に決まった3行を送り、使用量の返答を待つ"""
    answers = queue.Queue()

    def listen():  # 返答が途切れても待ち時間の上限を守れるよう、読み取りは別スレッドで行う
        with p.stdout:
            for line in p.stdout:
                try:
                    o = json.loads(line)
                except (ValueError, RecursionError):
                    continue
                if isinstance(o, dict) and "method" not in o and (o.get("id") == 2 or "error" in o):
                    return answers.put(o)
        answers.put(None)

    threading.Thread(target=listen, daemon=True).start()
    try:
        for message in ({"id": 1, "method": "initialize", "params": {"clientInfo": {"name": "shakudokei", "title": APP, "version": VERSION}}},
                        {"method": "initialized"},
                        {"id": 2, "method": "account/rateLimits/read", "params": {"excludeResetCreditDetails": True}}):
            p.stdin.write(json.dumps(message).encode() + b"\n")
        p.stdin.flush()
    except OSError:
        pass  # 起動直後に終了した
    end = time.monotonic() + CODEX_WAIT
    while time.monotonic() < end and not closing.is_set():
        try:
            return answers.get(timeout=0.2)
        except queue.Empty:
            pass
    raise TimeoutError


def stop(p):
    """入力を閉じると Codex は自分で終わる。終わらなければ、起動したものだけを止める。agy には入力が無い"""
    try:
        if p.stdin:
            p.stdin.close()
    except OSError:
        pass
    try:
        p.wait(0.5 if closing.is_set() else 3)
    except subprocess.TimeoutExpired:
        subprocess.run([system32("taskkill.exe"), "/T", "/F", "/PID", str(p.pid)], capture_output=True, timeout=10, creationflags=subprocess.CREATE_NO_WINDOW)


def read_codex(cfg):
    """今の使用量を Codex に聞く。聞けなければ理由の code と、記録に残る最後の値。{"windows", "at", "code", "detail", ...}"""
    try:
        exe = find_codex(cfg)
        if not exe:
            return codex_from_log("no_codex")
        # 使用量に要らない機能は止めて軽くする。将来この指定が使えなくなると起動しないので、減らしながら聞き直す
        light = ("--disable", "plugins", "--disable", "apps")
        for options in ((*light, "--log-dir", "."), ("--log-dir", "."), ()):  # . は、ask_codex が作る作業用フォルダー
            if answer := ask_codex(exe, options):
                break
        else:
            return codex_from_log("no_answer")
        result = answer.get("result")
        if not isinstance(result, dict):
            said = str(table(answer.get("error")).get("message") or "")
            said = said.split("; content-type=")[0][:80]  # 後ろに、サーバーが返したページの中身が付くことがある
            if re.search(r"authentication required|\b401\b|\b(sign|log) ?in\b", said, re.I):
                return codex_from_log("signed_out")
            return codex_from_log("refused" if said else "empty", said)
        groups = {k: v for k, v in table(result.get("rateLimitsByLimitId")).items() if isinstance(v, dict)}
        groups = groups or {"codex": table(result.get("rateLimits"))}
        windows = []
        for key in sorted(groups, key=lambda k: k != "codex"):
            windows += codex_windows(groups[key], "" if key == "codex" else str(groups[key].get("limitName") or key)[:16])
        if not windows:
            return codex_from_log("empty")
        credits = table(groups.get("codex", {}).get("credits"))
        return {"windows": windows, "at": int(time.time()), "code": "",
                "blocked": result.get("ordinaryUsageAllowed") is False,
                "resets": number(table(result.get("rateLimitResetCredits")).get("availableCount"), 1),
                "credits": "unlimited" if credits.get("unlimited") else str(credits.get("balance") or "")[:20] if credits.get("hasCredits") else ""}
    except TimeoutError:
        return codex_from_log("slow")
    except Exception as e:
        log_error(f"codex: {type(e).__name__}")
        return codex_from_log("failed", type(e).__name__)


def codex_from_log(code, detail=""):
    at, windows = read_codex_log()
    return {"windows": windows, "at": at, "code": code, "detail": detail}


# ---------------------------------------------------------------- Antigravity
def is_agy(path):
    return path.is_absolute() and path.name.lower() == "agy.exe" and path.is_file()


def find_agy(cfg):
    """Google の Antigravity CLI (agy.exe) の場所。無ければ None。デスクトップ版には入っていない"""
    found = [Path(cfg["agy_path"])] if cfg["agy_path"] else []
    found += [Path(p) / "agy.exe" for p in os.environ.get("PATH", "").split(os.pathsep) if os.path.isabs(p)]
    found.append(Path(os.environ.get("LOCALAPPDATA") or HOME / "AppData" / "Local") / "agy" / "bin" / "agy.exe")
    return next((p for p in found if is_agy(p)), None)


def last_turn():
    """Antigravity の会話ファイルのうち、いちばん新しい更新時刻。ファイルは開かない"""
    newest, now = 0.0, time.time() + MINUTE  # PC の時計が進んでいた間のファイルは、その時刻が来るまで数えない
    for app in ("antigravity", "antigravity-cli", "antigravity-ide"):
        try:
            with os.scandir(HOME / ".gemini" / app / "brain") as talks:
                for t in talks:
                    try:
                        at = os.stat(os.path.join(t.path, ".system_generated", "logs", "transcript.jsonl")).st_mtime
                        newest = max(newest, at if at < now else 0)
                    except OSError:
                        pass
        except OSError:
            pass
    return newest


def ask_agy(exe):
    """agy usage --json に使用量だけを聞く。AI は呼ばれない。{"code", "windows"}。サインイン、更新、インストールは、ここからはしない"""
    folder = tempfile.mkdtemp(prefix=AGY_TEMP)
    try:
        p = subprocess.Popen([str(exe), "usage", "--json"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=folder,
                             env={**os.environ, "AGY_CLI_DISABLE_AUTO_UPDATE": "true"}, creationflags=subprocess.CREATE_NO_WINDOW)
        end = time.monotonic() + AGY_WAIT
        try:
            while time.monotonic() < end and not closing.is_set():
                try:
                    return agy_limits(*p.communicate(timeout=0.2))
                except subprocess.TimeoutExpired:
                    pass
            return {"code": "agy_failed"}
        finally:
            stop(p)
    except OSError as e:
        log_error(f"agy: {type(e).__name__}")
        return {"code": "agy_failed"}
    finally:
        drop(folder)


def agy_limits(out, err=b""):
    """agy の返答から枠を取り出す。返答の文面は、うまくいかない理由を見分けるためだけに使い、残さない"""
    try:
        groups = table(table(table(json.loads(out)).get("command")).get("data")).get("groups")
    except (ValueError, RecursionError):
        groups = None
    if not isinstance(groups, list):
        said = (out + b"\n" + err).decode("utf-8", "replace")
        for code, words in (("agy_old", r"unknown (sub)?(command|flag|option|argument|shorthand)|unrecogni[sz]ed (command|flag|option|argument)|flag provided but not defined|unexpected argument"),
                            ("agy_failed", r"dial tcp|no such host|time(d |-)?out|deadline|connection|network|unavailable|try again|temporar|\b5\d\d\b"),  # すぐに直るかもしれないもの。下の2つは、人が動くまで聞かなくなる
                            ("agy_sign_in", r"\bnot (currently |yet )?(signed|logged)[ -]?in|\b(sign|log)[ -]?in (to|first|again|with)\b|unauthenticated|not authenticated|authentication (is )?required|\b401\b"),
                            ("agy_none", r"(\bnot|n't) (available|supported)\b.*\b(account|api[ -]?key|plan|tier)")):
            if re.search(words, said, re.I):
                return {"code": code}
        return {"code": "agy_failed"}
    windows = []
    for n, g in enumerate(map(table, groups)):
        for b in map(table, g["buckets"] if isinstance(g.get("buckets"), list) else ()):
            if not b or b.get("disabled") is True:
                continue
            name, left = str(b.get("id") or ""), number(b.get("remaining_fraction"))
            order, group = (-2, "Gemini") if name.startswith("gemini") else (-1, "Claude / GPT") if name.startswith("3p") else (n, str(g.get("name") or name)[:16])
            windows.append((order, {"bucket": name[:40], "group": group, "used": None if left is None else round(100 - 100 * max(0, min(1, left)), 2),
                                    "reset": stamp(b.get("reset_time")), "window": {"5h": H5, "weekly": WEEK}.get(str(b.get("window")), 0)}))
    windows = [w for _, w in sorted(windows, key=lambda x: (x[0], x[1]["window"] or math.inf))][:12]
    return {"code": "", "windows": windows} if any(w["used"] is not None for w in windows) else {"code": "agy_none"}


def load_agy():
    """antigravity.json: 前に読んだ数字と、いつ何回動かしたか。無いか壊れていれば、最初の状態"""
    try:
        d = table(json.loads(AGY_FILE.read_text(encoding="utf-8")))
    except (OSError, ValueError, RecursionError):
        d = {}
    rows, code, asked = d.get("windows"), d.get("code"), stamp(d.get("asked"))
    windows = [{"bucket": str(w.get("bucket"))[:40], "group": str(w.get("group"))[:16], "used": number(w.get("used"), 0, 100), "reset": stamp(w.get("reset")),
                "window": number(w.get("window"), 0, 366 * DAY) or 0} for w in map(table, rows if isinstance(rows, list) else ())][:12]
    return {"asked": asked if asked <= time.time() else 0, "day": str(d.get("day")), "runs": int(number(d.get("runs"), 0, 1000) or 0)}, \
        {"windows": windows, "at": stamp(d.get("at")), "code": code if code in ("agy_failed", *AGY_STOP) else "" if windows else "agy_waiting"}


# ---------------------------------------------------------------- Sakana AI
def clean_key(text):
    """前後の空白を除いた API キー。キーの形でなければ "" """
    text = text.strip()
    return text if re.fullmatch(r"[\x21-\x7e]{8,512}", text) else ""


def save_key(key):
    write_file(KEY_FILE, dpapi(key.encode("ascii"), True))


def load_key():
    """保存したキー。無いか、この Windows ユーザーでは元に戻せなければ "" """
    try:
        return clean_key(dpapi(KEY_FILE.read_bytes(), False).decode("ascii"))
    except (OSError, ValueError):
        return ""


def load_rest():
    """sakana.json: (最後に聞いてからの秒数, 休みの残りの秒数)。無いか、ありえない時刻なら (inf, 0)"""
    try:
        d = table(json.loads(REST_FILE.read_text(encoding="utf-8")))
    except (OSError, ValueError, RecursionError):
        d = {}
    now, asked, rest = time.time(), stamp(d.get("asked")), stamp(d.get("until")) - time.time()
    return now - asked if 0 < asked <= now else math.inf, rest if 0 < rest <= SAKANA_REST else 0


def sakana_connection():
    """Sakana AI への接続。行き先はここに書いたものだけで、設定では変わらない。別の場所へ回されても、ついていかない"""
    import http.client
    import ssl
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)  # 証明書と名前を確かめる
    context.load_default_certs()
    return http.client.HTTPSConnection("api.sakana.ai", timeout=SAKANA_WAIT, context=context)


def ask_sakana(key):
    """使用量だけを聞く。{"code", "windows", "at", ...}。キー、返事、エラーの文は、どこにも残さない"""
    body, end = b"", time.monotonic() + SAKANA_WAIT
    try:
        link = sakana_connection()
        try:
            link.request("GET", "/v1/usage", headers={"Authorization": f"Bearer {key}", "Accept": "application/json", "User-Agent": f"{APP}/{VERSION}"})
            r = link.getresponse()
            while r.status == 200 and len(body) < 1 << 20 and (part := r.read1(1 << 16)):
                body += part
                if time.monotonic() > end:
                    raise TimeoutError
            if r.status == 200 and r.length and len(body) < 1 << 20:  # 途中で切れた
                raise ConnectionError
        finally:
            link.close()
    except Exception as e:
        log_error(f"sakana: {type(e).__name__}")
        return {"code": "sakana_offline"}
    if r.status == 200:
        return sakana_limits(body)
    return {"code": {401: "key_refused", 403: "key_limited", 429: "sakana_busy"}.get(r.status, "sakana_offline" if r.status >= 500 else "sakana_changed")}


def sakana_limits(body):
    """返事から枠を取り出す。公開資料に無い形なので、思ったものと違えば "sakana_changed" """
    try:
        o = table(json.loads(body))
    except (ValueError, RecursionError):
        o = {}
    mode, micro = o.get("billing_mode"), number(table(o.get("pay_as_you_go")).get("available_amount_micro_usd"))
    if not isinstance(mode, str):
        return {"code": "sakana_changed"}
    cents = None if micro is None else round(micro / 10_000)
    money = "" if cents is None else f"{'-' if cents < 0 else ''}${abs(cents) / 100:,.2f}"
    if mode == "payasyougo" and money:
        return {"code": "sakana_balance", "detail": money}
    windows = []
    for key, window in (("window_usage", int(number(o.get("window_seconds"), HOUR, 366 * DAY) or H5)), ("weekly_usage", WEEK)):
        w = o.get(key) if mode in ("subscription", "subscription_then_payasyougo") else None
        if w is not None:
            used = number(table(w).get("usage_percent"))
            if used is None:
                return {"code": "sakana_changed"}
            windows.append({"used": used, "reset": stamp(w.get("reset_at")), "window": window})
    if not windows:
        return {"code": "sakana_none"}
    return {"code": "", "windows": windows, "at": int(time.time()), "credits": money if mode != "subscription" else ""}


# ---------------------------------------------------------------- 絵を描く
# 色は無彩色を基本にし、注意が要るところだけに使う
COL = {"bg": "#0D0D0F", "hover": "#17171A", "lift": "#242428", "pop": "#1C1C1F", "edge": "#3A3A3F", "field": "#2A2A2E", "ink": "#F5F5F7", "sub": "#A1A1A6",
       "dim": "#85858B", "track": "#2D2D31", "arc": "#D1D1D6", "mark": "#FFFFFF", "warn": "#FF9F0A", "bad": "#FF453A", "on": "#30B455"}
F_NUM = "Segoe UI Variable Display Semib|Segoe UI Semibold|Segoe UI"
F_NAME = "Segoe UI Variable Text Semibold|Segoe UI Semibold|Segoe UI"
F_JP = "Noto Sans JP Medium|Yu Gothic UI Semibold|Yu Gothic UI|Meiryo UI|Segoe UI"  # 本文。英語で使うときは、下の書体に替わる
F_EN = "Segoe UI Variable Text|Segoe UI"


class Gfx:
    """Windows の GDI+ で、輪郭のなめらかな図形と文字を1枚の絵に描く。座標は論理ピクセルで、k 倍して描く"""
    lib = fmt = None
    fonts = {}

    @classmethod
    def start(cls):
        if cls.lib:
            return
        g, F, P, I, U = ctypes.WinDLL("gdiplus"), ctypes.c_float, ctypes.c_void_p, ctypes.c_int, ctypes.c_uint
        for name, args in {
                "GdipCreateBitmapFromScan0": (I, I, I, I, P, P), "GdipGetImageGraphicsContext": (P, P), "GdipDisposeImage": (P,),
                "GdipDeleteGraphics": (P,), "GdipSetSmoothingMode": (P, I), "GdipSetPixelOffsetMode": (P, I),
                "GdipSetTextRenderingHint": (P, I), "GdipGraphicsClear": (P, U), "GdipFlush": (P, I), "GdipCreateSolidFill": (U, P), "GdipDeleteBrush": (P,),
                "GdipCreatePen1": (U, F, I, P), "GdipDeletePen": (P,), "GdipSetPenLineCap197819": (P, I, I, I),
                "GdipDrawArc": (P, P, F, F, F, F, F, F), "GdipDrawLine": (P, P, F, F, F, F), "GdipFillEllipse": (P, P, F, F, F, F),
                "GdipFillRectangle": (P, P, F, F, F, F), "GdipCreatePath": (I, P), "GdipDeletePath": (P,),
                "GdipAddPathArc": (P, F, F, F, F, F, F), "GdipClosePathFigure": (P,), "GdipFillPath": (P, P, P), "GdipDrawPath": (P, P, P),
                "GdipCreateFontFamilyFromName": (ctypes.c_wchar_p, P, P), "GdipDeleteFontFamily": (P,), "GdipCreateFont": (P, F, I, I, P),
                "GdipStringFormatGetGenericTypographic": (P,), "GdipCloneStringFormat": (P, P), "GdipSetStringFormatFlags": (P, I),
                "GdipDrawString": (P, ctypes.c_wchar_p, I, P, P, P, P),
                "GdipMeasureString": (P, ctypes.c_wchar_p, I, P, P, P, P, P, P)}.items():
            getattr(g, name).argtypes = args
        token, base, fmt = ctypes.c_size_t(), ctypes.c_void_p(), ctypes.c_void_p()
        if g.GdiplusStartup(ctypes.byref(token), (ctypes.c_size_t * 3)(1, 0, 0), None):
            raise OSError(L("GDI+ を使えませんでした", "GDI+ is not available"))
        g.GdipStringFormatGetGenericTypographic(ctypes.byref(base))
        g.GdipCloneStringFormat(base, ctypes.byref(fmt))
        g.GdipSetStringFormatFlags(fmt, 0x4000 | 0x1000 | 0x800)  # はみ出しを切らない・折り返さない・末尾の空白も測る
        cls.lib, cls.fmt = g, fmt

    @classmethod
    def font(cls, names, px):
        key = (names, round(px, 2))
        if key not in cls.fonts:
            for name in names.split("|"):
                fam, f = ctypes.c_void_p(), ctypes.c_void_p()
                if cls.lib.GdipCreateFontFamilyFromName(name, None, ctypes.byref(fam)):
                    continue
                bad = cls.lib.GdipCreateFont(fam, px, 0, 2, ctypes.byref(f))
                cls.lib.GdipDeleteFontFamily(fam)
                if not bad:
                    cls.fonts[key] = f
                    break
            else:
                raise OSError(L(f"書体がありません: {names}", f"Font not found: {names}"))
        return cls.fonts[key]

    def __init__(self, w, h, k):
        self.start()
        self.w, self.h, self.k = w, h, k
        self.buf = (ctypes.c_ubyte * (w * h * 4))()
        self.im, self.g = ctypes.c_void_p(), ctypes.c_void_p()
        if self.lib.GdipCreateBitmapFromScan0(w, h, w * 4, 0x22009, self.buf, ctypes.byref(self.im)) or \
                self.lib.GdipGetImageGraphicsContext(self.im, ctypes.byref(self.g)):
            raise OSError(L("描く場所を用意できませんでした", "Could not create the picture"))
        self.lib.GdipSetSmoothingMode(self.g, 5)
        self.lib.GdipSetPixelOffsetMode(self.g, 4)
        self.lib.GdipSetTextRenderingHint(self.g, 4)

    def close(self):
        if self.g:
            self.lib.GdipDeleteGraphics(self.g)
            self.lib.GdipDisposeImage(self.im)
            self.g = None

    __del__ = close

    @staticmethod
    def argb(c):
        """#RRGGBB か #RRGGBBAA"""
        return (int(c[7:9], 16) if len(c) > 7 else 255) << 24 | int(c[1:7], 16)

    def clear(self, c):
        self.lib.GdipGraphicsClear(self.g, self.argb(c))

    def _brush(self, c, draw):
        b = ctypes.c_void_p()
        self.lib.GdipCreateSolidFill(self.argb(c), ctypes.byref(b))
        draw(b)
        self.lib.GdipDeleteBrush(b)

    def _pen(self, c, width, cap, draw):
        p = ctypes.c_void_p()
        self.lib.GdipCreatePen1(self.argb(c), width * self.k, 2, ctypes.byref(p))
        self.lib.GdipSetPenLineCap197819(p, cap, cap, 0)  # 2: 丸い端 / 0: 平らな端
        draw(p)
        self.lib.GdipDeletePen(p)

    def arc(self, x, y, r, width, start, sweep, c, cap=2):
        k = self.k
        self._pen(c, width, cap, lambda p: self.lib.GdipDrawArc(self.g, p, (x - r) * k, (y - r) * k, 2 * r * k, 2 * r * k, start, sweep))

    def line(self, x0, y0, x1, y1, width, c, cap=2):
        k = self.k
        self._pen(c, width, cap, lambda p: self.lib.GdipDrawLine(self.g, p, x0 * k, y0 * k, x1 * k, y1 * k))

    def dot(self, x, y, r, c):
        k = self.k
        self._brush(c, lambda b: self.lib.GdipFillEllipse(self.g, b, (x - r) * k, (y - r) * k, 2 * r * k, 2 * r * k))

    def rect(self, x, y, w, h, c):
        k = self.k
        self._brush(c, lambda b: self.lib.GdipFillRectangle(self.g, b, x * k, y * k, w * k, h * k))

    def rrect(self, x, y, w, h, r, c, line=0):
        """角の丸い四角。line があれば、塗らずにその太さの枠線だけを描く"""
        k, path = self.k, ctypes.c_void_p()
        x, y, w, h, d = x * k, y * k, w * k, h * k, 2 * min(r, w / 2, h / 2) * k
        self.lib.GdipCreatePath(0, ctypes.byref(path))
        for ax, ay, a in ((x, y, 180), (x + w - d, y, 270), (x + w - d, y + h - d, 0), (x, y + h - d, 90)):
            self.lib.GdipAddPathArc(path, ax, ay, d, d, a, 90)
        self.lib.GdipClosePathFigure(path)
        if line:
            self._pen(c, line, 0, lambda p: self.lib.GdipDrawPath(self.g, p, path))
        else:
            self._brush(c, lambda b: self.lib.GdipFillPath(self.g, b, path))
        self.lib.GdipDeletePath(path)

    @staticmethod
    def face(text, names):
        """日本語の文字が混ざるときは、全体を日本語の書体でそろえる"""
        if re.search(r"[\u2e80-\uffef]", text):
            return F_JP
        return F_EN if names == F_JP and _lang == "en" else names

    def size(self, text, names, px):
        names = self.face(text, names)
        out = (ctypes.c_float * 4)()
        self.lib.GdipMeasureString(self.g, text, -1, self.font(names, px * self.k), (ctypes.c_float * 4)(0, 0, 99999, 999), self.fmt, out, None, None)
        return out[2] / self.k, out[3] / self.k

    def text(self, x, y, text, names, px, c, anchor="l"):
        """y は文字の縦の中央。anchor は x が指す位置（l 左 / c 中央 / r 右）"""
        names = self.face(text, names)
        w, h = self.size(text, names, px)
        x -= {"l": 0, "c": w / 2, "r": w}[anchor]
        box = (ctypes.c_float * 4)(x * self.k, round((y - h / 2) * self.k), 99999, 999)
        self._brush(c, lambda b: self.lib.GdipDrawString(self.g, text, -1, self.font(names, px * self.k), box, self.fmt, b))
        return w

    def wrap(self, text, names, px, width):
        """幅に収まるように行へ分ける。英単語とアドレスは、入るかぎり途中で切らない"""
        lines = []
        for para in text.split("\n"):
            line = ""
            for word in re.findall(r"[^\s\u2e80-\uffef]+ ?|.", para):
                fits = self.size(line + word.rstrip(), names, px)[0] <= width
                if fits or (line and word in "、。）」％"):  # 行の頭に来ると読みにくい文字は、前の行に残す
                    line += word
                elif self.size(word.rstrip(), names, px)[0] <= width:
                    head = line[-1:] if line[-1:] in "「（" else ""  # 開くかっこは、行の終わりに残さない
                    lines.append(line[:len(line) - len(head)].rstrip())
                    line = head + word
                else:  # 1行に入らない長い語は、文字の単位で詰める
                    for ch in word:
                        if line and self.size(line + ch, names, px)[0] > width:
                            lines.append(line.rstrip())
                            line = ""
                        line += ch
            lines.append(line.rstrip())
        return lines

    def ppm(self):
        self.lib.GdipFlush(self.g, 1)
        m, out = bytes(self.buf), bytearray(self.w * self.h * 3)
        out[0::3], out[1::3], out[2::3] = m[2::4], m[1::4], m[0::4]
        return b"P6 %d %d 255\n" % (self.w, self.h) + out


# ---------------------------------------------------------------- 部品
def draw_ring(g, x, y, r, used, bg):
    """使用率の輪。白い目盛りは期間の経過。used は動いている途中の値"""
    size, width = 21.5, 4.0
    if r["used"] is None:  # 今の使用率が分からない
        g.arc(x, y, size, width, 0, 360, COL["track"], 0)
        g.line(x - 4.5, y, x + 4.5, y, 2, COL["sub"])
        return
    full, hot, elapsed = is_full(r) and used >= 99.5, is_hot(r), r["elapsed"]
    color = COL["bad"] if is_full(r) else COL["warn"] if hot else COL["arc"]
    if full:
        g.dot(x, y, size - 5, COL["bad"] + "30")
    g.arc(x, y, size, width, 0, 360, color if full else COL["track"], 0)
    if not full and used >= 0.5:
        cap = math.degrees(width / 2 / size)  # 丸い端のぶんを内側に入れて、先端を値の位置に合わせる
        g.arc(x, y, size, width, -90 + cap, max(0.1, 3.6 * min(used, 99) - 2 * cap), color)
    if elapsed is not None:
        a = math.radians(elapsed * 3.6 - 90)
        c, s, i, o = math.cos(a), math.sin(a), size - width / 2 - 1.5, size + width / 2 + 1.5
        gap = 3 if elapsed < 6 else 5  # 始まってすぐは、目盛りのすき間で小さな使用量が隠れないようにする
        g.line(x + (i - 0.6) * c, y + (i - 0.6) * s, x + (o + 0.6) * c, y + (o + 0.6) * s, gap, bg, 0)
        g.line(x + i * c, y + i * s, x + o * c, y + o * s, 2, COL["mark"], 0)
    n = str(round(used))
    g.text(x, y, n, F_NUM, 15 if len(n) > 2 else 17, COL["warn"] if hot and not is_full(r) else COL["ink"], "c")


class Surface:
    """1枚の絵として描く画面の部品。paint(g, 面) が描き、押せる場所を hits に (x, y, 幅, 高さ, 名前, 動作) で入れる。
    名前が None の場所は、下にあるものを押せなくする"""

    def __init__(self, tk, parent, paint, bg):
        self.tk, self.paint, self.bg = tk, paint, bg
        self.g = self.photo = self.hot = self.down = self.key = None  # hot: マウスの下 / down: 押している / key: キーボードで選んだ
        self.hits = []
        self.label = tk.Label(parent, bd=0, highlightthickness=0, bg=bg)
        self.label.bind("<Destroy>", self.free)

    def free(self, _):
        """窓を閉じたら、絵のメモリーをすぐに返す"""
        if self.g:
            self.g.close()
        self.g = self.photo = None

    def draw(self, w, h, k):
        if self.g is None or (self.g.w, self.g.h, self.g.k) != (w, h, k):
            if self.g:
                self.g.close()
            self.g, self.photo = Gfx(w, h, k), self.tk.PhotoImage(master=self.label, width=w, height=h)
            self.label.configure(image=self.photo)
        self.g.clear(self.bg)
        self.hits = []
        self.paint(self.g, self)
        self.photo.configure(data=self.g.ppm(), format="ppm")

    def redraw(self):
        if self.g:
            self.draw(self.g.w, self.g.h, self.g.k)

    def at(self, e):
        """マウスの下にある、押せる場所"""
        x, y = e.x / self.g.k, e.y / self.g.k
        hit = next((h for h in reversed(self.hits) if h[0] <= x < h[0] + h[2] and h[1] <= y < h[1] + h[3]), None)
        return hit if hit and hit[4] is not None else None

    def clickable(self):
        """押せる場所の上で色と形を変え、離したときに動作を呼ぶ"""
        def move(e):
            h = self.at(e)
            if (h and h[4]) != self.hot:
                self.hot = h and h[4]
                self.label.configure(cursor="hand2" if h else "")
                self.redraw()

        def leave(_):
            self.hot = None
            self.redraw()

        def press(e):
            self.key = None
            self.down = (self.at(e) or [None] * 5)[4]

        def release(e):
            h = self.at(e)
            if h and h[4] == self.down:
                h[5]()

        for name, f in (("<Motion>", move), ("<Leave>", leave), ("<ButtonPress-1>", press), ("<ButtonRelease-1>", release)):
            self.label.bind(name, f)
        return self


# ---------------------------------------------------------------- 本体
def first_copy():
    """最初の1つなら、合図 (イベント) を返す。すでに動いていれば、そちらに合図を送って None を返す"""
    ctypes.set_last_error(0)
    signal = kernel32.CreateEventW(None, False, False, f"Local\\{APP}.show")
    first_copy.lock = kernel32.CreateMutexW(None, False, f"Local\\{APP}.lock")  # 終わるまで持っておく
    if ctypes.get_last_error() != 183:  # 183: 同じ名前のものがある
        return signal
    kernel32.SetEvent(signal)
    return None


def run():
    signal = first_copy()
    if not signal:
        return
    first_run = not CONFIG_FILE.exists()
    try:
        raw, config_ok = load_json(CONFIG_FILE)
        typed, manual_ok = load_json(MANUAL_FILE)
    except OSError as e:  # 最初の状態で始めると、次の保存で前の設定が消えてしまう
        log_error(f"settings: {e!r}")
        name = mask(str(e.filename))
        alert(L(f"設定ファイルを開けませんでした。ほかのプログラムが使っているかもしれません。少し待ってから、開き直してください。\n\n{name}",
                f"A settings file could not be opened. Another program may be using it. Please wait a moment and start again.\n\n{name}"))
        return
    cfg = clean_config(raw)
    set_language(cfg["language"])
    try:
        import tkinter as tk
        from tkinter import filedialog, messagebox
    except ImportError as e:
        log_error(f"tkinter: {e}")
        alert(L("この Python には、画面の部品 (tkinter) が入っていません。\npython.org の Python を、標準の設定で入れ直してください。",
                "This Python has no tkinter, which draws the windows.\nPlease install Python from python.org with the default options."))
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (OSError, AttributeError):
        pass

    manual = clean_manual(typed)
    state = {key: {"code": "loading"} for key in AUTO}
    codex = {"asked": 0.0, "seen": None, "fails": 0}  # asked: 最後に聞いた時刻 / seen: そのときの記録ファイルの更新時刻
    terminal = {"asked": -math.inf, "at": 0, "fails": 0, "force": False, "ok": False}  # ターミナル版の Claude Code。at: そこから得た数字の時刻
    agy = {"turn": 0.0, "since": 0.0, "asked": 0, "day": "", "runs": 0}  # turn: 会話ファイルのいちばん新しい更新時刻 / since: まだ読んでいない使用に気づいた時刻 / asked: 最後に agy を動かした時刻 / runs: day に動かした回数
    sakana = {"asked": -math.inf, "until": 0.0, "keys": 0}  # until: 多すぎると言われたあと、聞かずに待つ時刻 / keys: キーを入れ直した回数
    due = {"local": 0.0, "claude": 0.0, "codex": 0.0, "sakana": 0.0}  # 次に読む時刻（PC の時計を直しても止まらないよう time.monotonic で数える）
    results = queue.Queue()

    front = user32.GetForegroundWindow()  # 開く前に使っていた画面
    root = tk.Tk()
    root.title(APP)
    root.configure(bg=COL["bg"])
    root.overrideredirect(True)
    # 画面の動作の中で起きたエラーも、記録に残す（pythonw では、どこにも表示されないため）
    root.report_callback_exception = lambda kind, value, tb: log_error("".join(traceback.format_exception(kind, value, tb)))
    root.attributes("-topmost", cfg["on_top"])  # 端の場所は確保してあるので、ふだんは手前に出さなくても隠れない
    scale = root.winfo_fpixels("1i") / 96.0
    try:
        Gfx.start()
        pen = Gfx(1, 1, scale)  # 文字の幅を測る用
        for names in (F_NUM, F_NAME, F_JP, F_EN):
            Gfx.font(names, 12)
    except OSError as e:
        root.destroy()
        log_error(f"gdi+: {e!r}")
        reason = mask(str(e))
        alert(L(f"画面を描く準備ができませんでした。\n\n{reason}", f"Could not get ready to draw.\n\n{reason}"))
        return

    def paint_icon(g, _):
        """窓のアイコン: 使用率の輪"""
        g.rrect(0, 0, 32, 32, 7, COL["bg"])
        g.arc(16, 16, 9.5, 3.6, 0, 360, "#48484D", 0)
        g.arc(16, 16, 9.5, 3.6, -90, 245, COL["ink"])

    icon = Surface(tk, root, paint_icon, COL["bg"])
    icon.draw(32, 32, 1)
    root.iconphoto(True, icon.photo)
    flag = ctypes.c_int(1)
    user32.SystemParametersInfoW(0x1042, 0, ctypes.byref(flag), 0)
    still = not flag.value  # Windows の「アニメーション効果」がオフなら、動きをつけない

    def outer(win):
        """窓の外枠のハンドル"""
        return user32.GetParent(win.winfo_id()) or win.winfo_id()

    def save_config():
        try:
            save_json(CONFIG_FILE, cfg)
        except OSError as e:
            log_error(f"config not saved: {e!r}")
            say(L("保存できず", "Not saved"), 2500)

    # ---- 場所
    root.update_idletasks()
    appbar = AppBar(outer(root))
    area = [0, 0, 120, 600]  # パネルの場所（実ピクセル）
    screen = {"now": None, "moved": False, "over": None}  # over: パネルを後ろへ下げさせた、全画面の窓

    def place():
        w = int(cfg["width"] * scale)
        try:
            x, y, ww, hh = appbar.place(w, cfg["edge"])
        except OSError as e:
            log_error(f"appbar: {e!r}")
            ww = hh = 0
        if ww <= 0 or hh <= 0:
            x, y, ww, hh = 0 if cfg["edge"] == "left" else root.winfo_screenwidth() - w, 0, w, root.winfo_screenheight()
        area[:] = [x, y, ww, hh]
        root.geometry(f"{ww}x{hh}+{x}+{y}")

    def watch():
        """画面の大きさやタスクバーが変わったら置き直す。全画面の窓が出ている間は、後ろに下がる"""
        try:
            now = display_now()
            if now != screen["now"]:
                screen["moved"] = True  # 続けて変わることが多いので、落ち着いてから1回だけ置き直す
                if now[2] != screen["now"][2]:
                    appbar.on = False  # タスクバーが作り直されると、確保した場所も忘れられている
                screen["now"] = now
            elif screen["moved"] and now[2]:
                screen["moved"] = False
                close_menu()
                pop_hide()
                place()
                for move in list(sheets.values()):
                    move(0)
                for d in root.winfo_children():
                    if isinstance(d, tk.Toplevel):
                        beside(d)
                render()
                paint()
            if cfg["on_top"]:
                over = next((w for w in (user32.GetForegroundWindow(), screen["over"]) if w != outer(root) and fills_screen(w)), None)
                if bool(over) != bool(screen["over"]):
                    root.attributes("-topmost", not over)
                    if over:
                        user32.SetWindowPos(outer(root), 1, 0, 0, 0, 0, 0x13)  # 一番後ろへ。大きさと場所は変えず、入力も移さない
                screen["over"] = over
        finally:
            root.after(1000, watch)

    before = [None]  # パネルを押す前に使っていた画面

    def give_back():
        """パネルを押したせいで移った入力を、使っていた画面へ返す"""
        if before[0] and user32.GetForegroundWindow() == outer(root):
            user32.SetForegroundWindow(before[0])

    def dress(win):
        """Windows 11 の角丸・影と、暗い色のタイトルバーにする（対応していない Windows では何も変わらない）"""
        for key, val in ((33, 2), (20, 1), (34, 0x3F3A3A)):  # 角丸 / 暗いタイトルバー / 縁の色
            try:
                ctypes.windll.dwmapi.DwmSetWindowAttribute(ctypes.c_void_p(outer(win)), key, ctypes.byref(ctypes.c_int(val)), 4)
            except (OSError, AttributeError):
                pass

    # ---- パネルの絵。左の列はいつも5時間、右の列はいつも週
    HEAD, FOOT = 34, 44  # 上の見出しと、下のボタンの高さ
    cards = []  # 表示中の欄を上から順に: {"key", "title", "items", "h", "rows", "detail", ...}
    pos = {}  # 欄の今の位置。並べ替えのときに、なめらかに動かす
    shown_used = {}  # 輪の今の値 {(欄, 枠): [前の値, 新しい値, 始めた時刻]}
    drag = {"key": None, "y": 0, "on": False, "at": 0, "grab": 0, "now": 0, "order": [], "dots": False, "menu": False}
    look = {"over": None, "scroll": 0.0, "note": "", "tick": 0.0, "moving": False, "dots": False, "flash": False}

    def zoom():
        """幅を広げたら、中身も1.5倍まで大きくする"""
        return scale * min(1.5, max(1.0, 1 + (area[2] / scale - 120) / 160))

    def columns():
        w = area[2] / zoom()
        return w / 2 - min(40, w * 0.2333), w / 2 + min(40, w * 0.2333)

    def lay(c):
        """欄の中身の位置を決める。(種類, x, y, 中身) を items に入れる"""
        left, right = columns()
        x0, edge = left - 21, area[2] / zoom() - 8
        items, groups = [], []
        for r in c["rows"]:
            if not groups or groups[-1][0] != r["group"]:
                groups.append((r["group"], []))
            groups[-1][1].append(r)
        room = right - 24 - x0 - 6  # 左の列が空いているときに、名前を置ける幅
        beside = (len(c["rows"]) == 1 and not c["note"] and not groups[0][0] and c["rows"][0]["window"] == WEEK
                  and pen.size(c["title"], F_NAME, 13)[0] <= room)
        y = 10
        if not beside:
            title, c["px"] = c["title"], 13
            while pen.size(title, F_NAME, c["px"])[0] > edge - x0 and len(title) > 2:  # 長い名前は少し小さくして、それでも入らなければ省く
                if c["px"] > 11:
                    c["px"] -= 0.5
                else:
                    title = title.rstrip("…")[:-1] + "…"
            items.append(("name", x0, y + 8, title))
            y += 21
        if c["note"]:
            for line in pen.wrap(c["note"], F_JP, 11, edge - x0):
                items.append(("bad" if c["bad"] else "note", x0, y + 6, line))
                y += 16
            y += 2
        for n, (name, rows) in enumerate(groups):
            lines = []
            for r in rows:
                col = right if r["window"] == WEEK else left if r["window"] == H5 else (left + right) / 2  # どちらでもない枠は中央
                if not lines or any(abs(x - col) < 50 for x in lines[-1]):
                    lines.append({})
                lines[-1][col] = r
            side = name and len(rows) == 1 and right in lines[0] and pen.size(name, F_JP, 11.5)[0] <= room
            if name and not side:
                y += 5 if n else 0
                items.append(("group", x0, y + 6, name))
                y += 19
            for line in lines:
                if side:
                    items.append(("group", x0, y + 24, name))
                if beside:
                    items.append(("name", x0, y + 24, c["title"]))
                words = False
                for col, r in sorted(line.items()):
                    cap = when(r["reset"], True) if r["reset"] else L("リセット済", "Reset") if r["state"] == "past" else ""
                    if r["window"] not in (H5, WEEK, 0):
                        cap = f"{window_name(r['window'])} {cap}".strip()
                    words = words or bool(cap)
                    items.append(("ring", col, y + 24, r))
                    if cap:
                        items.append(("hot" if is_hot(r) else "cap", col, y + 58, cap))
                y += 73 if words else 57
        c["items"], c["h"] = items, y + 3

    def used_now(r):
        a = shown_used.get(r["slot"])
        if not a:
            return r["used"] or 0.0
        t = min(1.0, (time.monotonic() - a[2]) / 0.6)
        return a[1] if t >= 1 else a[0] + (a[1] - a[0]) * (1 - (1 - t) ** 3)

    def draw_card(g, c, y):
        bg = COL["bg"]
        if drag["on"] and drag["key"] == c["key"]:
            bg = COL["lift"]
        elif look["over"] == c["key"] and not drag["on"]:
            bg = COL["hover"]
        if bg != COL["bg"]:
            g.rrect(4, y + 1, area[2] / g.k - 8, c["h"] - 2, 12, bg)
        for kind, x, dy, v in c["items"]:
            if kind == "ring":
                draw_ring(g, x, y + dy, v, used_now(v), bg)
            elif kind == "name":
                g.text(x, y + dy, v, F_NAME, c.get("px", 13), COL["ink"])
            elif kind in ("cap", "hot"):
                px = min(11.5, 11.5 * 52 / g.size(v, F_JP, 11.5)[0]) if x != area[2] / g.k / 2 else 11.5  # 隣の列とぶつからない大きさ
                g.text(x, y + dy, v, F_JP, px, COL["ink" if kind == "hot" else "dim"], "c")
            else:
                g.text(x, y + dy, v, F_JP, 11.5 if kind == "group" else 11, COL["warn" if kind == "bad" else "sub"])

    def limit_scroll():
        look["scroll"] = max(0.0, min(look["scroll"], sum(c["h"] for c in cards) - (area[3] / zoom() - HEAD - FOOT)))

    def paint_panel(g, _):
        w, h, k = area[2] / g.k, area[3] / g.k, g.k
        for c in cards:
            if not (drag["on"] and c["key"] == drag["key"]):
                y = HEAD + pos.get(c["key"], 0) - look["scroll"]
                if y < h and y + c["h"] > 0:
                    draw_card(g, c, round(y * k) / k)
        if drag["on"] and find(drag["key"]):
            draw_card(g, find(drag["key"]), round((drag["now"] - drag["grab"]) * k) / k)
        g.rect(0, 0, w, HEAD - 2, COL["bg"])
        if cards:
            for x, window in zip(columns(), (H5, WEEK)):
                g.text(x, 20, window_name(window), F_JP, 11.5, COL["dim"], "c")
        else:
            for i, line in enumerate(g.wrap(L("表示するサービスは、下の ••• から設定を開いて選べます。", "Press ••• below and open the settings to choose services."), F_JP, 11.5, w - 24)):
                g.text(12, 22 + i * 18, line, F_JP, 11.5, COL["sub"])
        g.rect(0, h - FOOT, w, FOOT, COL["bg"])
        if look["scroll"] > 0:  # 隠れている欄がある側に、細い線を出す
            g.rect(11, HEAD - 3, w - 22, 1, COL["edge"])
        if sum(c["h"] for c in cards) - look["scroll"] > h - HEAD - FOOT + 1:
            g.rect(11, h - FOOT, w - 22, 1, COL["edge"])
        if look["note"]:
            g.text(w / 2, h - 22, look["note"], F_JP, 11, COL["sub"], "c")
        else:
            if look["dots"]:
                g.rrect(w / 2 - 22, h - 35, 44, 26, 13, COL["lift"])
            for i in (-1, 0, 1):
                g.dot(w / 2 + i * 7, h - 22, 1.9, COL["ink" if look["dots"] else "sub"])
        if look["flash"]:
            for x, y, ww, hh in ((0, 0, w, 3), (0, h - 3, w, 3), (0, 0, 3, h), (w - 3, 0, 3, h)):
                g.rect(x, y, ww, hh, COL["ink"])

    face = Surface(tk, root, paint_panel, COL["bg"])
    face.label.pack(fill="both", expand=True)

    def paint():
        face.draw(max(1, area[2]), max(1, area[3]), zoom())

    def animate():
        """動いている間だけ、続けて描く"""
        now = time.monotonic()
        step_time, look["tick"] = min(0.05, now - look["tick"]), now
        moving, y = drag["on"], 0.0
        for c in cards:
            p = pos.get(c["key"], y)
            step = y if still or abs(y - p) < 0.4 else p + (y - p) * (1 - math.exp(-step_time * 16))
            pos[c["key"]] = step
            moving = moving or step != y
            y += c["h"]
        moving = moving or any(now - a[2] < 0.65 for a in shown_used.values())
        try:
            paint()
        except Exception as e:  # 1回描けなくても、次に描くときに立ち直れるようにする
            log_error(f"paint: {e!r}")
            moving = False
        look["moving"] = moving
        if moving:
            root.after(15, animate)

    def wake():
        if not look["moving"]:
            look["moving"], look["tick"] = True, time.monotonic()
            animate()

    def say(text, ms=0):
        """下のボタンの場所に、短い知らせを出す"""
        look["note"] = text
        paint()
        if ms:
            root.after(ms, lambda: look["note"] == text and say(""))

    def show_yourself(times=6):
        """もう一度起動されたとき、手前に出て枠を光らせる。入力は奪わない"""
        if times == 6:
            root.attributes("-topmost", True)
            root.lift()
        look["flash"] = times % 2 == 0 and times > 0
        paint()
        if times:
            root.after(220, lambda: show_yourself(times - 1))
        else:
            root.attributes("-topmost", cfg["on_top"] and not screen["over"])

    # ---- 詳しい説明（マウスを止めると、欄の横に出る）
    pop = {"w": None, "s": None, "h": 0, "key": None, "wait": None}

    def paint_pop(g, c):
        """高さを返す"""
        w, y = 264, 24
        g.text(18, y, c["title"], F_NAME, 14.5, COL["ink"])
        if c["checked"]:
            g.text(w - 18, y, c["checked"], F_JP, 11, COL["dim"], "r")
        y += 26
        for r in c["rows"]:
            g.text(18, y + 1, f"{r['group']}  {window_name(r['window'])}".strip(), F_JP, 12.5, COL["sub"])
            if r["used"] is None:
                g.line(w - 28, y + 1, w - 19, y + 1, 2, COL["sub"])
            else:
                x = w - 18 - g.text(w - 18, y + 2, L("% 使用", "% used"), F_JP, 11.5, COL["sub"], "r")
                g.text(x - 2, y, str(round(r["used"])), F_NUM, 19, COL["bad" if is_full(r) else "warn" if is_hot(r) else "ink"], "r")
            y += 21
            back = ""
            if r["reset"]:
                at, rest = when(r["reset"]), until(r["reset"])
                back = L(f"{at} にリセット（{rest}）", f"Resets {at} ({rest})")
            if r["state"] == "past":
                back = L("入力した値の期限が過ぎています", "This figure is out of date") if r.get("hand") else L("前回の記録のあとにリセット", "Reset since the last reading")
            if r["state"] == "unknown":
                back = "\n".join(x for x in (L("使用率は提供されていません", "No percentage is reported"), back) if x)
            if r.get("at") and c["at"] and c["at"] - r["at"] > HOUR:  # ほかの枠より古い入力
                back += ("\n" if back else "") + as_of(r["at"])
            for text, col in ((pace(r), COL["ink"]), (back, COL["dim"])):
                for line in g.wrap(text, F_JP, 12, w - 36) if text else ():
                    g.text(18, y, line, F_JP, 12, col)
                    y += 18
            y += 12
        for text in c["detail"]:
            for line in g.wrap(text, F_JP, 11.5, w - 36):
                g.text(18, y, line, F_JP, 11.5, COL["sub"])
                y += 17
            y += 6
        return y - (0 if c["detail"] else 2)

    def float_window(paint_fn, w, h, x, y):
        """枠のない小さな窓。x, y は実ピクセル"""
        t = tk.Toplevel(root)
        t.withdraw()
        t.overrideredirect(True)
        t.configure(bg=COL["pop"])
        s = Surface(tk, t, paint_fn, COL["pop"])
        s.label.pack()
        s.draw(int(w * scale), int(h * scale), scale)
        y = max(area[1] + 8, min(y, area[1] + area[3] - int(h * scale) - 8))
        t.geometry(f"{int(w * scale)}x{int(h * scale)}+{int(x)}+{int(y)}")
        t.attributes("-topmost", True)
        t.update_idletasks()
        dress(t)
        t.deiconify()
        return t, s

    def beside_panel(w):
        """パネルの隣（画面の内側）の x"""
        gap = int(8 * scale)
        return area[0] + area[2] + gap if cfg["edge"] == "left" else area[0] - int(w * scale) - gap

    def pop_hide():
        if pop["wait"]:
            root.after_cancel(pop["wait"])
        if pop["w"]:
            pop["w"].destroy()
        pop.update(w=None, key=None, wait=None)

    def pop_show(key):
        pop_hide()
        if not find(key) or drag["on"] or menu["w"]:
            return
        h = paint_pop(pen, find(key))
        pop.update(key=key, h=h)
        y = area[1] + (HEAD + pos.get(key, 0) - look["scroll"]) * zoom()
        pop["w"], pop["s"] = float_window(lambda g, s: find(key) and paint_pop(g, find(key)), 264, h, beside_panel(264), y)

    def find(key):
        return next((c for c in cards if c["key"] == key), None)

    # ---- マウス
    def card_at(e):
        y = e.y / zoom()
        if HEAD <= y < area[3] / zoom() - FOOT:
            for c in cards:
                top = HEAD + pos.get(c["key"], 0) - look["scroll"]
                if top <= y < top + c["h"]:
                    return c["key"]
        return None

    def on_dots(e):
        k = zoom()
        return e.y / k >= area[3] / k - FOOT and abs(e.x / k - area[2] / k / 2) < 30

    def hover(e):
        key, dots = card_at(e), on_dots(e)
        f = user32.GetForegroundWindow()
        if f and f != outer(root):
            before[0] = f
        if (key, dots) == (look["over"], look["dots"]):
            return
        was = pop["w"] is not None
        look.update(over=key, dots=dots)
        face.label.configure(cursor="hand2" if dots else "")
        pop_hide()
        if key:  # 通り過ぎただけでは出さない。出ているときに隣へ移ったら、すぐ切り替える
            pop["wait"] = root.after(80 if was else 600, lambda: pop_show(key))
        paint()

    def leave(_=None):
        if drag["key"]:
            return
        look.update(over=None, dots=False)
        face.label.configure(cursor="")
        pop_hide()
        paint()

    # 欄の並べ替え（ドラッグ）
    def sorted_keys():
        return list(dict.fromkeys([*cfg["order"], *SERVICES]))

    def press(e):
        key = card_at(e)
        drag.update(key=key, y=e.y_root, on=False, dots=on_dots(e), menu=bool(menu["w"]))
        if key:
            drag["grab"] = e.y / zoom() - (HEAD + pos.get(key, 0) - look["scroll"])

    def drag_move(e):
        if not drag["key"]:
            return
        if not drag["on"]:
            if abs(e.y_root - drag["y"]) < 6 * scale:  # 押しただけのときは動かさない
                return
            pop_hide()
            drag.update(on=True, order=[c["key"] for c in cards])
            face.label.configure(cursor="fleur")
        drag["at"], drag["now"] = time.monotonic(), e.y / zoom()
        me = find(drag["key"])
        if not me:
            return
        top = drag["now"] - drag["grab"] - HEAD + look["scroll"]
        others, y, to = [c for c in cards if c is not me], 0.0, 0
        for c in others:  # 動かしている欄の上端が、ほかの欄の半分を越えたら入れ替える
            to += top > y + c["h"] / 2
            y += c["h"]
        cards[:] = others[:to] + [me] + others[to:]
        wake()

    def drag_end(e):
        key, moved, dots = drag["key"], drag["on"], drag["dots"]
        if moved:
            pos[key] = drag["now"] - drag["grab"] - HEAD + look["scroll"]  # 離した場所から、決まった場所へ収める
        drag.update(key=None, on=False, dots=False)
        face.label.configure(cursor="")
        if moved:
            now = [c["key"] for c in cards]
            if now != drag["order"] and key in now:
                keys = [k for k in sorted_keys() if k != key]  # 表示していない欄の位置は保つ
                i = now.index(key)
                keys.insert(keys.index(now[i + 1]) if i + 1 < len(now) else keys.index(now[i - 1]) + 1, key)
                cfg["order"] = keys
                save_config()
            render()
            wake()
        elif dots and on_dots(e):
            close_menu() if drag["menu"] else open_menu()
            return
        elif key and card_at(e) == key and pop["key"] != key:
            pop_show(key)
        give_back()

    sheets = {}  # 中身を動かせる窓 {部品: 動かす関数}

    def wheel(e):
        if e.widget is face.label and not drag["on"]:
            look["scroll"] -= e.delta / 120 * 48
            limit_scroll()
            pop_hide()
            paint()
        elif e.widget in sheets:
            sheets[e.widget](-e.delta / 120 * 48)

    def can_type(key):
        """数字を手で入力できる欄か"""
        return key in HAND or key == "claude"

    def edit_at(e):
        press(e)  # 続けて押したときも、ドラッグを始められるようにする
        drag["dots"], key = False, drag["key"]
        if key and can_type(key):
            drag["key"] = None
            pop_hide()
            edit_manual(key)

    for name, f in (("<Motion>", hover), ("<Leave>", leave), ("<ButtonPress-1>", press), ("<B1-Motion>", drag_move), ("<ButtonRelease-1>", drag_end),
                    ("<Double-Button-1>", edit_at), ("<Button-3>", lambda e: open_menu(e))):
        face.label.bind(name, f)
    root.bind_all("<MouseWheel>", wheel)

    # ---- 欄
    def hand_card(key):
        rec = manual.get(key) or {}
        rows = hand_rows(rec)
        old, age = rows and all(r["state"] == "past" for r in rows), ago(rec.get("at", 0))
        how = L("ダブルクリックで数字を変えられます。", "Double-click to change the figures.") if rows else L("ダブルクリックでも、右クリックでも入力できます。", "Double-click or right-click to enter figures.")
        return {"key": key, "title": SERVICES[key], "rows": [] if old else rows, "bad": False,
                "note": L("要更新", "Needs update") if old else "" if rows else L("ダブルクリックで\n入力", "Double-click\nto enter"),
                "checked": L(f"入力 {age}", f"Entered {age}") if rows else "", "at": rec.get("at", 0), "detail": [x for x in (rec.get("memo"), how) if x]}

    def auto_card(key):
        s = state[key]
        rows, at, code = rows_of(s.get("windows") or []), s.get("at", 0), s["code"]
        if can_type(key) and any(r["state"] != "past" for r in hand_rows(manual.get(key))) and (not rows or manual[key]["at"] > at):
            return hand_card(key)  # 手入力のほうが新しい
        short, detail = explain(code, s.get("detail", ""))
        detail = [detail] if detail else []
        if key == "claude" and code == "waiting":
            detail.append(L(f"欄を右クリックすると、{RELOAD} をコピーできます。", f"Right-click the card to copy {RELOAD}."))
        if key == "antigravity" and steps(key):
            detail.append(L("入れ方のページと「もう一度確認」は、欄を右クリックすると出ます。", "Right-click the card for the install page and \"Check again\".") if code == "no_agy" else
                          L("「もう一度確認」は、欄を右クリックすると出ます。", "Right-click the card for \"Check again\"."))
        if code in TYPE_CODES:
            detail.append(by_hand())
        if rows and code:
            detail.insert(0, L("下の理由で、今の値は確認できていません。", "The current figures could not be checked:"))
        if key == "claude" and not code:
            detail.append(L("5分おきに更新します。", "Updated every 5 minutes.") if terminal["ok"] else L("Claude Code のセッション中に更新します。", "Updates during Claude Code sessions."))
        if key == "antigravity" and not code:
            detail.append(L("Antigravity を使ったあとに更新します。「今すぐ更新」でも、前回のあとに使っていなければ、この値のままです。",
                            "Updated after you use Antigravity. Without new use, \"Refresh now\" keeps these figures."))
        if key == "sakana" and code in SAKANA_FINE:
            detail.append(L("10分おきに更新します。試験用で、非公式の方法で読んでいます。", "Updated every 10 minutes. Experimental, read in an unofficial way."))
        if key == "sakana" and code in KEY_CODES:
            detail.append(L("欄を右クリックすると、キーを入れられます。", "Right-click the card to enter a key."))
        if key == "sakana" and code in ("sakana_offline", "sakana_changed"):
            detail.append(L("10分おきに、もう一度確認します。", "It is checked again every 10 minutes."))
        if s.get("blocked") and not any(map(is_full, rows)):
            detail.append(L("上限に達しています。", "The limit has been reached."))
        if s.get("resets"):
            detail.append(L(f"使用量のリセット権: あと{s['resets']}回", f"Usage resets you can still use: {s['resets']}"))
        if s.get("credits"):
            credits = L("無制限", "unlimited") if s["credits"] == "unlimited" else s["credits"]
            detail.append(L(f"クレジット: {credits}", f"Credits: {credits}"))
        # 古い値は、見出しで分かるようにする。Antigravity は時間では読み直さないので、聞けなかったときと、使ったのに10分読めていないときも
        behind = key == "antigravity" and (code not in ("", "loading") or (agy["since"] and time.time() - agy["since"] > 10 * MINUTE))
        stale = rows and (behind or time.time() - at > {"codex": 2 * CODEX_EVERY, "sakana": 2 * SAKANA_EVERY + MINUTE}.get(key, 6 * HOUR))
        note = "\n".join(x for x in (short if behind else "", as_of(at)) if x) if stale else "" if rows else short
        return {"key": key, "title": SERVICES[key], "rows": rows, "note": note, "bad": not rows and code in BAD_CODES,
                "checked": "" if not rows else L("5時間以内の値", "From the last 5 hours") if s.get("early") and time.time() - at < H5 else ago(at), "at": at, "detail": detail}

    def render():
        """欄の中身を作り直す"""
        if drag["on"]:
            if time.monotonic() - drag["at"] < 10:  # ドラッグ中は作り直さない（離したときに作る）
                return
            drag.update(key=None, on=False)  # 離した合図が届かなかった
            face.label.configure(cursor="")
        made = {key: auto_card(key) for key in state if cfg[key]} | {key: hand_card(key) for key in cfg["hand"]}
        cards[:] = [made[k] for k in sorted_keys() if k in made]
        now, live = time.monotonic(), set()
        for c in cards:
            lay(c)
            for n, r in enumerate(c["rows"]):
                k = r["slot"] = (c["key"], r["group"], r["window"], n)
                live.add(k)
                was, used = shown_used.get(k), r["used"] or 0.0
                if not was or was[1] != used:  # 値が変わったら、前の値からなめらかに動かす
                    shown_used[k] = [used_now(r) if was else 0.0, used, now - (9 if still else 0)]
        for k in [k for k in shown_used if k not in live]:
            del shown_used[k]
        for k in [k for k in pos if k not in made]:
            del pos[k]
        limit_scroll()
        if pop["w"]:  # 説明を出している間に数字が変わったら、その場で書き直す
            c = find(pop["key"])
            if c and paint_pop(pen, c) == pop["h"]:
                pop["s"].redraw()
            else:
                pop_show(pop["key"])
        if settings["draw"]:
            settings["draw"]()
        wake()

    # ---- 窓
    def pill(parent, text, command, main=False, width=0):
        """角の丸いボタン"""
        w, bg = max(width, pen.size(text, F_JP, 12.5)[0] + 30), parent.cget("bg")

        def draw(g, s):
            over = s.hot == "b"
            g.rrect(0, 0, w, 32, 9, ("#FFFFFF" if over else COL["ink"]) if main else ("#3D3D42" if over else "#303034"))
            if s.key:
                g.rrect(2, 2, w - 4, 28, 7, "#111113" if main else COL["ink"], 1.5)
            g.text(w / 2, 16, text, F_JP, 12.5, "#111113" if main else COL["ink"], "c")
            s.hits.append((0, 0, w, 32, "b", command))

        s = Surface(tk, parent, draw, bg).clickable()
        s.draw(int(w * scale), int(32 * scale), scale)
        s.label.surface = s

        def focus(on):
            s.key = "b" if on else None
            s.redraw()

        s.label.configure(takefocus=True)
        for name, f in (("<FocusIn>", lambda e: focus(True)), ("<FocusOut>", lambda e: focus(False)), ("<Return>", lambda e: command() or "break"),
                        ("<space>", lambda e: command() or "break")):
            s.label.bind(name, f)
        return s.label

    def dialog(title):
        d = tk.Toplevel(root)
        d.withdraw()
        d.title(title)
        d.configure(bg=COL["pop"], padx=int(22 * scale), pady=int(18 * scale))
        d.resizable(False, False)
        d.transient(root)  # 閉じるボタンだけのタイトルバーにする
        d.bind("<Escape>", lambda e: d.destroy())
        return d

    bar = int(36 * scale)  # タイトルバーの高さ

    def beside(d):
        """窓をパネルの隣に置く"""
        d.update_idletasks()
        w, h = d.winfo_reqwidth(), d.winfo_reqheight()
        x = beside_panel(0) + int(8 * scale) if cfg["edge"] == "left" else area[0] - w - int(24 * scale)
        d.geometry(f"+{int(x)}+{int(area[1] + max(4, (area[3] - h - bar) // 3))}")

    def present(d):
        """パネルの隣に出して、入力できる状態にする"""
        beside(d)
        dress(d)
        d.deiconify()
        d.lift()
        d.focus_force()

    opened = set()  # 「詳しく」を開いているサービス

    def paint_rows(g, s, rows, w, y):
        """設定と最初の窓の行を描き、次の y を返す"""
        def act(row, *args):
            row["act"](*args)
            if s.label.winfo_exists():
                s.redraw()

        def button(x, mid, text, name, f, main=False):
            """右端が x のボタン。左端を返す"""
            bw = g.size(text, F_JP, 12.5)[0] + 26
            hot = s.hot == name
            g.rrect(x - bw, mid - 14, bw, 28, 8, ("#FFFFFF" if hot else COL["ink"]) if main else "#3D3D42" if hot else "#303034")
            g.text(x - bw / 2, mid, text, F_JP, 12.5, "#111113" if main else COL["ink"], "c")
            s.hits.append((x - bw, mid - 14, bw, 28, name, f))
            return x - bw

        for n, row in enumerate(rows):
            kind = row["kind"]
            if kind == "head":
                y += 10 if n else 0
                g.text(24, y + 10, row["title"], F_JP, 12, COL["dim"])
                y += 28
                continue
            if kind == "text":
                for line in g.wrap(row["title"], F_JP, row.get("px", 12), w - 48):
                    g.text(24, y + 10, line, F_JP, row.get("px", 12), COL[row.get("col", "dim")])
                    y += round(row.get("px", 12) * 1.55)
                y += 6
                continue
            if kind == "links":
                y += 12
                g.rect(24, y, w - 48, 1, COL["edge"])
                x, y = 24, y + 24
                for i, (text, f) in enumerate(row["links"]):
                    tw = g.size(text, F_JP, 12)[0]
                    if x + tw > w - 24:
                        x, y = 24, y + 26
                    g.text(x, y, text, F_JP, 12, COL["ink" if s.hot == f"link{i}" else "sub"])
                    s.hits.append((x - 4, y - 13, tw + 8, 26, f"link{i}", f))
                    x += tw + 22
                y += 20
                continue
            mid, name, x = y + 20, row["id"], w - 24
            g.text(24, mid, row["title"], F_JP, 13.5, COL["ink"])
            if kind == "switch":
                x -= 42
                g.rrect(x, mid - 12, 42, 24, 12, COL["on"] if row["value"] else "#4A4A50")
                g.dot(x + (30 if row["value"] else 12), mid, 9.5, "#FFFFFF")
                s.hits.append((20, y, w - 40, 40, name, lambda row=row: act(row)))
                x -= 12
            elif kind == "pick":
                bw = row.get("cell", 44)
                x -= 2 + bw * len(row["choices"])
                g.rrect(x - 2, mid - 15, bw * len(row["choices"]) + 4, 30, 9, "#111113")
                for i, (v, text) in enumerate(row["choices"]):
                    if v == row["value"]:
                        g.rrect(x + i * bw, mid - 13, bw, 26, 7, "#4A4A50")
                    g.text(x + i * bw + bw / 2, mid, text, F_JP, 12.5, COL["ink" if v == row["value"] or s.hot == (name, v) else "sub"], "c")
                    s.hits.append((x + i * bw, mid - 15, bw, 30, (name, v), lambda v=v, row=row: act(row, v)))
            for i, (text, f) in enumerate(row.get("buttons", ())):
                x = button(x, mid, text, (name, "button", i), lambda f=f: act({"act": f})) - 8
            y += 46 if row.get("notes") else 40  # ボタンやスイッチと、説明がくっつかないようにする
            end = 0  # 説明の最後の行の右端
            for text, col in row.get("notes", ()):
                for line in g.wrap(text, F_JP, 11.5, w - 48):
                    end = 24 + g.text(24, y - 1, line, F_JP, 11.5, COL[col])
                    y += 17
                y += 3
            if row.get("about"):  # 押すと、その下に詳しい説明を開く
                name, text = (row["id"], "about"), L("閉じる", "Hide") if row["id"] in opened else L("詳しく", "Details")
                tw = g.size(text, F_JP, 11.5)[0]
                x = end + 12 if end and end + 12 + tw <= w - 24 else 24
                y -= 20 if x > 24 else 0
                g.text(x, y - 1, text, F_JP, 11.5, COL["ink" if s.hot == name else "dim"])
                g.rect(x, y + 7, tw, 1, COL["sub" if s.hot == name else "edge"])
                s.hits.append((x - 4, y - 11, tw + 8, 21, name, lambda row=row: act({"act": lambda: opened.symmetric_difference_update({row["id"]})})))
                y += 22
                for text in row["about"].split("\n") if row["id"] in opened else ():
                    for line in g.wrap(text, F_JP, 11.5, w - 48):
                        g.text(24, y - 1, line, F_JP, 11.5, COL["dim"])
                        y += 17
                    y += 5
            y += 4 if row.get("notes") else 0
        return y

    def scroll_window(title, width, rows, foot=None):
        """行を並べた窓。画面に入りきらないときは、中を動かせるようにする。文字が小さくならないよう、縮めるのは 3% まで。
        言語を切り替えられるよう、title() と rows() は描くたびに呼ぶ。rows() は行を返し、foot(g, 面, 幅, y) は下に残す部分（高さ56）を描く。(窓, 描き直す関数) を返す"""
        d = dialog(title())
        d.configure(padx=0, pady=0)
        at = {"y": 0.0, "h": 0.0, "whole": 0.0, "rows": 0, "px": 0}  # rows: 押せる場所のうち、行にあるものの数 / px: 窓の高さ（実ピクセル）
        tail = 56 if foot else 0

        def chosen(g, hits):
            """キーボードで選んだ場所を枠で囲む"""
            for x, y, w, h, name, _ in hits:
                if name is not None and name == s.key:
                    g.rrect(x - 1, y - 1, w + 2, h + 2, 9, COL["sub"], 1.5)

        def paint_all(g, s):
            w, h = width, at["h"]
            paint_rows(g, s, rows(), w, 14 - at["y"])
            at["rows"] = len(s.hits)
            chosen(g, s.hits)
            if foot:
                g.rect(0, h - tail, w, tail, COL["pop"])
                g.rect(0, h - tail, w, 1, COL["edge"])
                s.hits.append((0, h - tail, w, tail, None, None))
                foot(g, s, w, h - tail / 2)
                chosen(g, s.hits[at["rows"]:])
            view = h - tail
            if at["whole"] > view + 1:  # 全体のどこを見ているかを示す
                bar = max(28, view * view / at["whole"])
                g.rrect(w - 7, 4 + (view - 8 - bar) * at["y"] / (at["whole"] - view), 3, bar, 1.5, "#55555B")

        def redraw():
            if not d.winfo_exists():
                return
            d.title(title())
            s.hits = []
            at["whole"] = paint_rows(pen, s, rows(), width, 14) + 10
            room = area[3] - 48 * scale  # 窓の枠のぶんを残す
            k = min(scale, room / (at["whole"] + tail))
            k = scale if k < 0.97 * scale else k
            at["h"] = min(at["whole"] + tail, room / k)
            at["y"] = max(0.0, min(at["y"], at["whole"] - (at["h"] - tail)))
            y, was, at["px"], low = d.winfo_y(), at["px"], int(at["h"] * k), area[1] + area[3] - bar
            s.draw(int(width * k), at["px"], k)
            if y + was <= low < y + at["px"]:  # 行が増えて下にはみ出すときは、そのぶん上げる
                d.geometry(f"+{d.winfo_x()}+{low - at['px']}")

        def move(by):
            at["y"] += by
            redraw()

        def choose(step):
            """Tab で、押せる場所を順に選ぶ。隠れていれば、見えるところまで動かす"""
            hits = [h for h in s.hits if h[4] is not None]
            names = [h[4] for h in hits]
            hit = hits[(names.index(s.key) + step) % len(hits) if s.key in names else 0 if step > 0 else -1]
            s.key = hit[4]
            if s.hits.index(hit) < at["rows"]:
                at["y"] += min(0, hit[1] - 12) + max(0, hit[1] + hit[3] + 12 - (at["h"] - tail))
            redraw()
            return "break"

        def push(_):
            hit = next((h for h in s.hits if h[4] is not None and h[4] == s.key), None)
            if hit:
                hit[5]()

        s = Surface(tk, d, paint_all, COL["pop"]).clickable()
        s.redraw = redraw
        s.label.pack()
        sheets[s.label] = move
        s.label.bind("<Destroy>", lambda e: sheets.pop(s.label, None), add="+")
        for key, by in (("<Up>", -48), ("<Down>", 48), ("<Prior>", -300), ("<Next>", 300), ("<Home>", -9999), ("<End>", 9999)):
            d.bind(key, lambda e, by=by: move(by))
        for key, f in (("<Tab>", lambda e: choose(1)), ("<Shift-Tab>", lambda e: choose(-1)), ("<Return>", push), ("<space>", push)):
            d.bind(key, f)
        redraw()
        present(d)
        return d, redraw

    # ---- 文字を入れる窓の部品
    pad = int(8 * scale)
    families = root.tk.splitlist(root.tk.call("font", "families"))

    def font(px):
        return next((f for f in (F_JP if _lang == "ja" else F_EN).split("|") if f in families), "Segoe UI"), -round(px * scale)

    def words(parent, text, col="sub"):
        return tk.Label(parent, text=text, bg=COL["pop"], fg=COL[col], font=font(12), anchor="w", justify="left")

    def entry(parent, text, width, **more):
        box = tk.Frame(parent, bg=COL["field"], highlightthickness=1, highlightbackground=COL["edge"])
        e = tk.Entry(box, font=font(13.5), width=width, bg=COL["field"], fg=COL["ink"], insertbackground=COL["ink"], relief="flat", bd=0,
                     selectbackground="#5A5A60", selectforeground=COL["ink"], **more)
        e.insert(0, text)
        e.pack(fill="x", padx=pad, pady=int(6 * scale))
        e.bind("<FocusIn>", lambda ev: box.configure(highlightbackground=COL["sub"]))
        e.bind("<FocusOut>", lambda ev: box.configure(highlightbackground=COL["edge"]))
        return box, e

    def notice(parent, texts, width):
        """文章を描いた部品。texts は (文, 色) の並び"""
        lines, y = [], 10
        for text, col in texts:
            for line in pen.wrap(text, F_JP, 12.5, width - 28):  # 行の終わりの句読点は、少しはみ出すことがある
                lines.append((y, line, COL[col]))
                y += 19
            y += 8
        s = Surface(tk, parent, lambda g, s: [g.text(2, y, line, F_JP, 12.5, col) for y, line, col in lines], COL["pop"])
        s.draw(int(width * scale), int(y * scale), scale)
        s.label.surface = s
        return s.label

    # ---- 手入力
    editing = {}  # 開いている入力の窓 {サービス: (窓, 今の言語で開き直す関数)}。同意の窓は "ask"

    def edit_manual(key, typed=None):
        """typed は、開き直すときに引き継ぐ入力の途中の文字 {枠: (割合, 日時), "memo": メモ}"""
        if key in editing and editing[key][0].winfo_exists():
            editing[key][0].lift()
            editing[key][0].focus_force()
            return
        rec = manual.get(key) or {}
        d = dialog(L(f"{SERVICES[key]} の数字を入力", f"Enter figures for {SERVICES[key]}"))
        d.attributes("-topmost", True)  # 公式ページを見ながら入力できるようにする
        grid = tk.Frame(d, bg=COL["pop"])

        for col, text in ((1, L("使った割合（%）", "Used (%)")), (2, L("リセット日時", "Resets on"))):
            words(grid, text).grid(row=0, column=col, sticky="w", padx=(0, pad), pady=(0, 3))
        entries = {}
        names = {win: window_name(sec) if sec else L("そのほか", "Other") for win, sec in WINDOWS.items() if sec or key != "claude"}
        for n, (win, name) in enumerate(names.items(), 1):
            old = rec.get(win) or {}
            words(grid, name, "ink").grid(row=n, column=0, sticky="w", padx=(0, pad * 2), pady=(0, pad))
            used = f"{old['used']:g}" if old else ""
            reset = f"{dt.datetime.fromtimestamp(old['reset']):%Y-%m-%d %H:%M}" if old.get("reset") else ""
            now_used, now_reset = typed[win] if typed else (used, reset)
            (box1, e1), (box2, e2) = entry(grid, now_used, 9), entry(grid, now_reset, 18)
            box1.grid(row=n, column=1, sticky="we", padx=(0, pad), pady=(0, pad))
            box2.grid(row=n, column=2, sticky="we", pady=(0, pad))
            entries[win] = (e1, e2, used, reset)
        grid.columnconfigure(2, weight=1)
        grid.pack(fill="x")
        day = dt.date.today() + dt.timedelta(days=3)
        example = f"{day.month}/{day.day} 07:00"
        words(d, L(f"日時は 17:00 や {example} の形で。リセット日時とメモは空欄でもかまいません。", f"Write the reset time like 17:00 or {example} (month/day). It and the note may be left blank."), "dim").pack(fill="x", pady=(2, int(10 * scale)))
        words(d, L("メモ（残り金額など）", "Note (such as remaining credit)")).pack(fill="x", pady=(0, 3))
        memo_box, memo = entry(d, typed["memo"] if typed else rec.get("memo", ""), 34)
        memo_box.pack(fill="x", pady=(0, int(12 * scale)))

        def ok():
            now = int(time.time())
            new = {"at": now, "memo": memo.get().strip()[:120]}
            wrong = L("入力エラー", "Please check")
            for win, (e1, e2, used0, reset0) in entries.items():
                used, reset = e1.get().strip(), e2.get().strip()
                if not used and not reset:
                    continue
                if not used:
                    messagebox.showerror(wrong, L(f"{names[win]}: 使った割合も入れるか、リセット日時を空にしてください。", f"{names[win]}: enter the percentage used as well, or clear the reset time."), parent=d)
                    return e1.focus_set()
                try:
                    value = number(float(used.rstrip("%％ ")), 0, 100)
                except ValueError:
                    value = None
                if value is None:
                    messagebox.showerror(wrong, L(f"{names[win]}: 使った割合は、0〜100の数字で入れてください。", f"{names[win]}: enter the percentage used, from 0 to 100."), parent=d)
                    return e1.focus_set()
                try:
                    sec = parse_reset(reset)
                except ValueError:
                    messagebox.showerror(wrong, L(f"{names[win]}: リセット日時を読み取れません。17:00 や {example} の形で入れてください。",
                                                  f"{names[win]}: this reset time could not be read. Write it like 17:00 or {example} (month/day)."), parent=d)
                    return e2.focus_set()
                same = (used, reset) == (used0, reset0)  # 変えていない枠の入力時刻は進めない
                new[win] = {"used": value, "reset": sec, "at": rec[win]["at"] if same else now}
            manual[key] = new
            try:
                save_json(MANUAL_FILE, manual)
            except OSError as e:
                log_error(f"manual not saved: {e!r}")
                messagebox.showerror(APP, L("保存できませんでした。", "Could not save."), parent=d)
                return
            d.destroy()
            render()

        row = tk.Frame(d, bg=COL["pop"])
        row.pack(fill="x")
        if key in PAGES:
            pill(row, L("公式ページを開く", "Open official page"), lambda: webbrowser.open(PAGES[key])).pack(side="left", padx=(0, pad * 3))
        pill(row, L("保存", "Save"), ok, True, 88).pack(side="right")
        pill(row, L("やめる", "Cancel"), d.destroy, False, 88).pack(side="right", padx=(0, pad))
        d.bind("<Return>", lambda e: ok())
        present(d)
        entries["five_hour"][0].focus_set()

        def again():
            if d.winfo_exists():
                now = {win: (e1.get(), e2.get()) for win, (e1, e2, *_) in entries.items()} | {"memo": memo.get()}
                d.destroy()
                edit_manual(key, now)

        editing[key] = (d, again)

    # ---- Antigravity と Sakana AI を自動にする前の、説明と同意
    def ask_first(key, adopt, typed="", whole=False):
        """何が起きるかを見せて、どう表示するかを選んでもらう。adopt(how, secret, got) の how は "auto" か "hand"。secret は確かめ終えた API キー、got はそのときの返事。
        Antigravity は説明が長いので、whole でなければ要点だけを見せる"""
        if "ask" in editing:
            editing["ask"][0].destroy()
        d, width = dialog(L(f"{SERVICES[key]} を自動で表示", f"Show {SERVICES[key]} automatically")), 540 if whole else 440  # 長い説明は、低い画面にも収まるように広げる
        d.attributes("-topmost", True)  # 公式ページを見ながら入力できるようにする
        *plain, risk = about[key]().split("\n")
        missing = key == "antigravity" and not found("agy")
        if key == "antigravity" and not whole:
            plain = [L("Google の公式コマンド agy をこの PC で動かして、使用率とリセット時刻だけを受け取ります。動かすのは、いま1回と、あなたが Antigravity を使ったあとです。使ったかどうかは会話ファイルの更新時刻で見ます。会話の中身とサインインの情報は読みません。",
                       "Runs Google's own command, agy, on this PC and receives only the percentages and reset times: once now, and after you use Antigravity, which it sees from the change times of the conversation files. It does not read your conversations or your sign-in.")]
        first = [(L("先に、Google の agy を一度インストールして、サインインしてください。この PC では見つかりません。もう入っているなら、場所を選んでください。",
                    "First install Google's agy once and sign in to it. It was not found on this PC. If you already have it, choose where it is."), "ink")] if missing else []
        notice(d, [*first, *((text, "sub") for text in plain), (risk, "ink")], width).pack()
        row = tk.Frame(d, bg=COL["pop"])
        box = None

        def close(how, secret="", got=None):
            d.destroy()
            adopt(how, secret, got)

        def pick():
            if choose_agy(d):
                d.destroy()
                ask_first(key, adopt)

        if key == "sakana":
            words(d, L("API キー（Ctrl + V で貼り付け）", "API key (paste it with Ctrl + V)")).pack(fill="x", pady=(2, 3))
            frame, box = entry(d, typed, 34, show="●")
            frame.pack(fill="x")
            said = words(d, "", "warn")
            said.configure(wraplength=int(width * scale))
            said.pack(fill="x", pady=(4, int(6 * scale)))
            pill(row, L("キーを作るページを開く", "Open the API key page"), lambda: webbrowser.open(KEY_PAGE)).pack(side="left")
        else:
            if missing:
                pill(row, L("agy の入れ方（Google）", "How to install agy"), lambda: webbrowser.open(AGY_PAGE), True).pack(side="left", padx=(0, pad))
                pill(row, L("agy.exe を選ぶ…", "Choose agy.exe…"), pick).pack(side="left", padx=(0, pad))
            pill(row, L("要点だけ", "Less") if whole else L("詳しく", "Details"), lambda: ask_first(key, adopt, whole=not whole)).pack(side="left")
        row.pack(fill="x", pady=(0, int(14 * scale)))
        answers = queue.Queue()
        trying = []

        def connect_key():
            """キーを1回だけ試す。使えると分かったときだけ、窓を閉じて使い始める"""
            secret = clean_key(box.get())
            if trying:
                return
            if not secret:
                said.configure(text=L("API キーの形ではありません。キー全体をコピーして、もう一度貼り付けてください。", "This is not a complete API key. Copy the whole key and paste it again."), fg=COL["warn"])
                return box.focus_set()
            if time.monotonic() < sakana["until"]:
                return said.configure(text=explain("sakana_busy")[1], fg=COL["warn"])
            trying.append(True)
            said.configure(text=L("Sakana AI に確認しています…", "Asking Sakana AI…"), fg=COL["sub"])
            threading.Thread(target=lambda: answers.put(ask_sakana(secret)), daemon=True).start()
            wait(secret)

        def wait(secret):
            if not d.winfo_exists():
                return
            if answers.empty():
                return root.after(100, wait, secret)
            trying.clear()
            got = answers.get()
            note_sakana(got["code"])
            if got["code"] in SAKANA_FINE:
                box.delete(0, "end")
                return close("auto", secret, got)
            if got["code"] in KEY_CODES:
                box.delete(0, "end")
                box.focus_set()
            said.configure(text=explain(got["code"])[1], fg=COL["warn"])

        go = connect_key if box else lambda: close("auto")
        row = tk.Frame(d, bg=COL["pop"])
        row.pack(fill="x")
        pill(row, L("手で入力する", "Type by hand"), lambda: close("hand")).pack(side="left")
        pill(row, L("同意して接続する", "Agree and connect") if box else L("同意して表示する", "Agree and show"), go, not missing).pack(side="right")
        pill(row, L("やめる", "Cancel"), d.destroy, False, 88).pack(side="right", padx=(0, pad))
        if box:
            d.bind("<Return>", lambda e: go())
        present(d)
        if box:
            box.focus_set()

        def again():
            if d.winfo_exists():
                ask_first(key, adopt, box.get() if box else "", whole)

        editing["ask"] = (d, again)

    # ---- メニュー（よく使うものだけ。残りは設定に置く）
    menu = {"w": None, "s": None, "items": [], "at": 0}

    def close_menu():
        w, menu["w"] = menu["w"], None
        if not w:
            return
        mine = user32.GetForegroundWindow() == outer(w)
        w.destroy()
        if mine and before[0]:
            user32.SetForegroundWindow(before[0])  # 使っていた画面へ入力を返す
        give_back()

    def paint_menu(g, s):
        y = 6
        for i, (text, act) in enumerate(menu["items"]):
            if text == "":
                g.rect(14, y + 4, 172, 1, COL["edge"])
                y += 9
                continue
            if s.hot == i:
                g.rrect(6, y, 188, 34, 8, "#36363B")
            g.text(18, y + 17, text, F_JP, 13, COL["ink"])
            s.hits.append((6, y, 188, 34, i, lambda act=act: (close_menu(), act())))
            y += 34

    def open_menu(e=None):
        if menu["w"]:
            close_menu()
            return
        pop_hide()
        key = card_at(e) if e else None
        menu["items"] = [
            *([(L("数字を入力…", "Enter figures…"), lambda: edit_manual(key)), ("", None)] if key and can_type(key) else []),
            *([(L(f"{RELOAD} をコピー", f"Copy {RELOAD}"), copy_reload), ("", None)] if key == "claude" and state[key]["code"] == "waiting" else []),
            *([*steps(key), ("", None)] if key and steps(key) else []),
            *([(L("今すぐ更新", "Refresh now"), refresh_now)] if any(cfg[k] for k in state) else []),
            (L("設定…", "Settings…"), open_settings), ("", None), (L("終了", "Quit"), quit_app)]
        menu["at"] = time.monotonic()
        h = sum(9 if t == "" else 34 for t, _ in menu["items"]) + 12
        left = cfg["edge"] == "left"
        x = e.x_root if e else area[0] + int(8 * scale) if left else area[0] + area[2] - int(208 * scale)
        if not left and e:
            x = e.x_root - int(200 * scale)
        y = e.y_root if e else area[1] + area[3] - FOOT * zoom() - int((h - 4) * scale)
        t, s = float_window(paint_menu, 200, h, x, y)
        menu["w"], menu["s"] = t, s.clickable()

        def arrow(step):
            can = [i for i, (text, _) in enumerate(menu["items"]) if text]
            s.hot = can[(can.index(s.hot) + step) % len(can)] if s.hot in can else can[0 if step > 0 else -1]
            s.redraw()

        def enter(_):
            hit = next((h for h in s.hits if h[4] == s.hot), None)
            if hit:
                hit[5]()

        t.bind("<Escape>", lambda _: close_menu())
        t.bind("<Down>", lambda _: arrow(1))
        t.bind("<Up>", lambda _: arrow(-1))
        t.bind("<Return>", enter)
        t.focus_force()

        def focus_out(_):
            """ほかの場所を押したら閉じる。••• を続けて2回押しただけのときは閉じない"""
            if menu["w"] is t:
                if time.monotonic() - menu["at"] < 0.6:
                    root.after(60, lambda: menu["w"] is t and t.focus_force())
                else:
                    root.after(120, lambda: menu["w"] is t and close_menu())

        t.bind("<FocusOut>", focus_out)

    def steps(key):
        """Antigravity と Sakana AI で、人がすることがあるときのボタン [(言葉, 動作)]"""
        code = state[key]["code"] if key in AUTO and cfg[key] else ""
        if key == "antigravity" and code not in ("", "loading", "agy_cap"):
            return [(L("もう一度確認", "Check again"), lambda: start_agy("click")), *([(L("agy の入れ方…", "Install agy…"), lambda: webbrowser.open(AGY_PAGE))] if code == "no_agy" else [])]
        return [(L("キーを入れる…", "Enter key…"), new_key)] if key == "sakana" and code in KEY_CODES else []

    def new_key():
        ask_first("sakana", lambda *a: adopt("sakana", *a))

    def copy_reload():
        root.clipboard_clear()
        root.clipboard_append(RELOAD)
        say(L("コピーしました", "Copied"), 1800)

    def refresh_now():
        refresh(True)
        why, code = start_agy("refresh"), state["antigravity"]["code"]
        if why not in ("", "off") and not any(cfg[k] for k in state if k != "antigravity"):
            return say(explain(code)[0] if code in AGY_STUCK else L("使ったあとに更新", "Updates after use") if why == "same" else L("5分に1回まで", "Every 5 min at most"), 2500)
        say(L("更新中…", "Updating…"))
        since = time.monotonic()

        def wait():
            waiting = [lane for lane in busy if lane != "claude" or time.monotonic() - terminal["asked"] < CLAUDE_WAIT]
            if waiting and time.monotonic() - since < 90:
                root.after(200, wait)
            else:  # デスクトップ版の Claude Code には、ここから聞く方法がない。値が古ければ、いつ更新されるかを言う
                none = cfg["claude"] and not state["claude"].get("windows")
                old = cfg["claude"] and not none and time.time() - state["claude"]["at"] > CLAUDE_EVERY + 5
                bad = waiting or none or (old and terminal["ok"]) or any(cfg[k] and state[k]["code"] not in SAKANA_FINE for k in state if k != "claude")
                say(L("まだ数字なし", "No figures yet") if none and not cfg["codex"] else L("一部は更新できず", "Some not updated") if bad else
                    L("Claude は使うと更新", "Claude: after use") if old else L("更新しました", "Updated"), 2500 if old else 1800)
        root.after(500, wait)

    # ---- 設定と、最初の窓
    settings, welcomed = {"w": None, "draw": None}, {"w": None}

    def owner():
        """知らせの窓を出す親。設定の窓は、閉じたあとだと使えない"""
        w = settings["w"]
        return w if w is not None and w.winfo_exists() else root

    # サービスを選ぶと何が起きるか。1行目が要点で、あとは詳しい説明
    def about_claude():
        place = tilde(mod_dir(cfg))
        return L("Claude Code から、5時間と週の使用率とリセット時刻だけを受け取ります。会話とサインインの情報は読みません。\n"
                 f"置くもの: Claude Code 用の小さな部品（mod）を {place} に置きます。mod はすべてのセッションで動き、開いたときと応答のたび、デスクトップ版では5分おきにも、数字を ~\\.shakudokei\\claude.json に書きます。オフにすると、どちらも消します。\n"
                 "起動するもの: ターミナル版の Claude Code があれば、画面を出さずに claude -p /usage を動かします。オンにしたときやフォルダーを選んだとき、パネルを開いたとき、「今すぐ更新」を押したときと、5分おきです。古い版（2.1.287 より前）には聞きません。あなたのフックやプラグインは動かさず、AI への質問も送りません。\n"
                 "通信: Claude Code が、自分で Anthropic と通信します。そのとき、自分のサインインを更新することがあります。\n"
                 "読むもの: mod が動ける設定かを知るため、置くときと、まだ数字が無い間は settings.json を開き、disableAllHooks の値だけを使います。\n"
                 "必要なもの: Claude Code（ターミナル版 2.1.287、デスクトップ版 2.1.286 以降）と、サブスクリプションのプラン。",
                 "Receives only the 5-hour and weekly percentages and reset times from Claude Code. It reads no conversations and no sign-in data.\n"
                 f"Adds: a small add-on for Claude Code (a mod) in {place}. It runs in every session and writes the figures to ~\\.shakudokei\\claude.json when a session opens, after each response and, in the desktop app, every 5 minutes. Switching this off deletes both.\n"
                 "Starts: claude -p /usage without a window, if you have the terminal version of Claude Code. It runs when you switch this on or choose the folder, when the panel starts, on \"Refresh now\" and every 5 minutes. Versions before 2.1.287 are not asked. Your own hooks and plugins do not run, and no question is sent to the AI.\n"
                 "Network: Claude Code itself contacts Anthropic, and may renew its own sign-in while doing so.\n"
                 "Reads: to see whether mods can run, it opens settings.json when it installs the mod and while there are no figures, and uses only the value of disableAllHooks.\n"
                 "Needs: Claude Code (2.1.287 or later in the terminal, 2.1.286 or later in the desktop app) and a subscription plan.")

    def about_codex():
        return L("インストール済みの Codex に、使用量だけを聞きます。会話は始めません。\n"
                 "起動するもの: codex app-server を、画面を出さずに動かします（codex.cmd なら cmd.exe を通します）。オンにしたときや場所を選んだとき、パネルを開いたとき、5分おき、Codex を使ったあとと、うまく聞けなかったあと（どちらも1分に1回まで）、「今すぐ更新」を押したときです。答えずに終わったら、2回まで起動し直します。\n"
                 "通信: Codex が、いつもどおり自分で OpenAI と通信します。\n"
                 "読むもの: 使ったかどうかを知るため、セッション記録の更新時刻を見ます。Codex から使用量が得られないとき（見つからない、サインインしていない、エラーなど）だけ、直近8日の記録の中を探し、使用量の部分だけを使います。\n"
                 "書くもの: Codex の作業用ファイルを一時フォルダーに作らせ、1回ごとに消します。会話の題名を含むことがあります。途中で止まって残ったものは、次に開いたときに消します。",
                 "Asks your installed Codex for the usage figures only. It does not start a conversation.\n"
                 "Starts: codex app-server without a window (a codex.cmd through cmd.exe), when you switch this on or choose where it is, when the panel starts, every 5 minutes, after you use Codex or when a request fails (at most once a minute), and on \"Refresh now\". If it ends without an answer, it is started again up to twice.\n"
                 "Network: Codex itself contacts OpenAI as usual.\n"
                 "Reads: the modified times of the session log files, to see whether you used Codex. Only when Codex gives no figures (not found, not signed in, an error), it searches the logs of the last 8 days and uses only the usage part.\n"
                 "Writes: Codex puts its work files, which can include conversation titles, into a temporary folder that is deleted after each request. What a crash leaves behind is deleted at the next start.")

    def about_antigravity():
        return L("Google の公式コマンド agy usage --json をこの PC で動かして、Antigravity の使用率とリセット時刻だけを受け取ります。AI への質問は送らず、利用枠も減りません。\n"
                 f"動かすのは、「同意して表示する」か「もう一度確認」を押したとき、agy.exe を選んだときと、あなたが Antigravity を使ったあとだけです。使ったあとは5分に1回まで（「今すぐ更新」を押したときも同じ）、全部で1日{AGY_DAY}回までです。時間がたっただけでは動かしません。\n"
                 "通信: agy が、自分のサインインで Google と通信します。\n"
                 "読むもの: 使ったかどうかを知るため、~\\.gemini にある会話ファイルの更新時刻と、最後に PC を触った時刻を見ます。会話の中身とサインインの情報は読みません。\n"
                 "必要なもの: Antigravity CLI（agy）1.5.22 以降と、Antigravity と同じ Google アカウントでのサインイン。\n"
                 "このアプリは Google の承認を受けていません。規約に反すると判断されると、Antigravity を使えなくなることがあります。心配な場合は、数字を手で入力してください。",
                 "Runs Google's own command, agy usage --json, on this PC and receives only the percentages and reset times. It sends no question to the AI and uses none of your limit.\n"
                 f"It runs only when you press \"Agree and show\" or \"Check again\" or choose agy.exe, and after you use Antigravity: then at most every 5 minutes, also on \"Refresh now\", and {AGY_DAY} times a day in all. It never runs just because time has passed.\n"
                 "Network: agy contacts Google with its own sign-in.\n"
                 "Reads: the modified times of the conversation files in ~\\.gemini and the time you last touched this PC, to see whether you used Antigravity. It does not read your conversations or your sign-in.\n"
                 "Needs: the Antigravity CLI (agy) 1.5.22 or later, signed in to the same Google account as Antigravity.\n"
                 "Google has not approved this app, and can suspend your Antigravity access if it judges that its terms were broken. If you do not want that risk, type the figures by hand.")

    def about_sakana():
        return L("試験用です。作者の環境で試しただけなので、ほかの環境やプランでは数字が出ないことがあります。\n"
                 "あなたの API キーを使い、Sakana AI（api.sakana.ai）に使用量だけを問い合わせます。接続するとき、パネルを開いたとき、10分おきと、「今すぐ更新」を押したときです。モデルは呼び出しません。\n"
                 "送るもの: API キーと、このアプリの名前と版だけです。ほかの場所へは送りません。\n"
                 "書くもの: 使えると確かめたキーを、Windows の機能で暗号化して ~\\.shakudokei\\sakana.key に、最後に聞いた時刻を sakana.json に保存します。オフにすると、どちらも消します。同じ Windows ユーザーで動くほかのプログラムからは守れないので、このパネル専用のキーを作ることをおすすめします。\n"
                 "非公式の方法です。この取得先は Sakana AI の公式ソフトが使っていますが、公開資料には載っていません。Sakana AI の承認は受けておらず、予告なく使えなくなることや、規約に反すると判断されてアカウントを止められることがあります。",
                 "Experimental: tried only on the author's own PC and plan, so it may show no figures on yours.\n"
                 "Uses your API key to ask Sakana AI (api.sakana.ai) for your usage only: when you connect, when the panel starts, every 10 minutes and on \"Refresh now\". It does not call a model.\n"
                 "Sends: the API key and the name and version of this app, nothing else and nowhere else.\n"
                 "Writes: once the key is known to work, it is encrypted by Windows and kept in ~\\.shakudokei\\sakana.key; the time of the last request goes into sakana.json. Switching this off deletes both. The key is not protected from other programs of the same Windows user, so a separate key for this panel is best.\n"
                 "This is unofficial. Sakana AI's own software uses this address, but the public documents do not list it. Sakana AI has not approved this app. It may stop working without notice, and Sakana AI could suspend your account if it judges that its terms were broken.")

    def claude_notes():
        place = tilde(claude_dir(cfg))
        return [(L(f"見つかりました: {place}", f"Found: {place}") if claude_dir(cfg).is_dir() else
                 L(f"Claude Code が見つかりません（{place}）。チャットだけを使っている場合は、数字を手で入力できます。",
                   f"Claude Code was not found ({place}). If you use only the chat, you can type the figures by hand."), "sub")]

    looked = {}

    def found(name):
        """codex か agy の場所。マウスを動かすたびに探し直さないよう、少しの間は覚えておく"""
        if name not in looked or time.monotonic() - looked[name][0] > 5:
            looked[name] = time.monotonic(), (find_codex if name == "codex" else find_agy)(cfg)
        return looked[name][1]

    def codex_notes():
        place = tilde(found("codex") or "")
        return [(L(f"見つかりました: {place}", f"Found: {place}") if place else
                 L("Codex が見つかりません。別の場所にあるときは「ファイルを選ぶ…」から。", "Codex was not found. If it is somewhere else, press \"Choose file…\"."), "sub")]

    def agy_notes():
        place = tilde(found("agy") or "")
        return [(L(f"見つかりました: {place}", f"Found: {place}") if place else
                 L("agy が見つかりません。自動で表示するには、一度だけインストールが必要です。", "agy was not found. To show the figures automatically, it has to be installed once."), "sub")]

    def shown_name(key, hand):
        """スイッチの名前。試験用のものは、そう書く"""
        name = SERVICES[key]
        return L(f"{name}（試験用）", f"{name} (experimental)") if key == "sakana" and not hand else name

    def short_note(key, on):
        """最初の窓で、サービスの名前の下に出す短い1行。オンにしたら、何が起きるかを言う。on は False / True か "auto" / "hand" """
        if key == "claude":
            if on:
                return L("Claude Code に小さな部品（mod）を置き、ターミナル版があれば起動して、使用率だけを受け取ります。",
                         "Adds a small mod to Claude Code, starts the terminal version if you have it, and receives only the percentages.")
            return L("Claude Code が見つかりました。", "Found Claude Code.") if claude_dir(cfg).is_dir() else L("Claude Code が必要です。チャットだけでは読めません。", "Needs Claude Code. The chat alone is not enough.")
        if key == "codex":
            if on and found("codex"):
                return L("Codex を画面を出さずに起動し、使用量だけを聞きます。", "Starts Codex without a window and asks only for the usage.")
            return L("Codex が見つかりました。", "Found Codex.") if found("codex") else L("Codex が必要です。この PC では見つかりません。", "Needs Codex, which was not found on this PC.")
        if on == "hand":
            return L("公式の画面で見た数字を、手で入力します。", "You type the figures you see on the official page.")
        if key == "sakana":
            return L("あなたの API キーで、10分おきに使用量だけを問い合わせます。", "Asks for your usage every 10 minutes with your API key.") if on else L("API キーが必要です。手入力もできます。", "Needs your API key. You can also type the figures.")
        if on and found("agy"):
            return L("あなたが使ったあとに agy を動かし、使用量だけを聞きます。", "Runs agy after you use Antigravity and asks only for the usage.")
        return L("agy が見つかりました。", "Found agy.") if found("agy") else L("Google の agy を一度入れる必要があります。手入力もできます。", "Needs Google's agy, installed once. You can also type the figures.")

    def reading_text():
        """パネルの見方"""
        return L("輪の数字は使った割合（%）、白い目盛りは期間の経過です。使うペースが速いか残りが少ないとオレンジ、上限に達すると赤になります。欄にマウスを置くと、詳しく出ます。",
                 "The number in a ring is the percentage used, and the white tick shows how much of the period has passed. "
                 "Orange means you are using it fast or little is left, red means the limit is reached. Rest the mouse on a card for details.")

    def places(key):
        """見つからないか、自分で選んだときだけ、場所を選ぶボタンを出す"""
        if key == "claude" and (cfg["claude_dir"] or not claude_dir(cfg).is_dir()):
            return [(L("フォルダー…", "Choose folder…"), choose_claude)]
        if key == "codex" and (cfg["codex_path"] or not found("codex")):
            return [(L("ファイルを選ぶ…", "Choose file…"), choose_codex)]
        return []

    about = {"claude": about_claude, "codex": about_codex, "antigravity": about_antigravity, "sakana": about_sakana}  # 「詳しく」で開く説明

    def unofficial():
        return {"kind": "text", "px": 11, "title": L(f"{APP} {VERSION}。非公式のツールです。Anthropic、OpenAI、Google、Sakana AI とは関係ありません。",
                                                     f"{APP} {VERSION}. An unofficial tool, not affiliated with Anthropic, OpenAI, Google or Sakana AI.")}

    def connect():
        """mod を置く。うまくいかなければ知らせる"""
        try:
            code = link_claude(cfg)
        except OSError as e:
            log_error(f"link: {e!r}")
            messagebox.showerror(APP, L(f"mod を置けませんでした（{type(e).__name__}）。", f"Could not install the mod ({type(e).__name__})."), parent=owner())
            return
        if code:
            messagebox.showinfo(APP, explain(code, tilde(claude_dir(cfg)))[1] + "\n\n" + by_hand(), parent=owner())

    def changed(lane=""):
        """使うサービスが変わったとき。lane はすぐに読み直すもの（local / codex）"""
        save_config()
        for key in state:
            if not cfg[key]:
                state[key] = {"code": "loading"}
        if lane:
            due[lane] = 0.0
        if lane == "local":
            due["claude"] = 0.0
            terminal["fails"] = 0
        if lane == "codex":
            codex.update(seen=None, fails=0)
        render()
        refresh()

    def adopt(key, how, secret="", got=None, ask=True):
        """同意の窓で選んだとおりに、Antigravity か Sakana AI の表示を始める。手入力なら、ask のとき入力の窓も開く"""
        if secret:
            try:
                save_key(secret)
            except OSError as e:
                log_error(f"key not saved: {type(e).__name__}")
                messagebox.showerror(APP, L("新しいキーを保存できませんでした。前のキーを使い続けます。", "The new key could not be saved. The previous one is still used.") if cfg[key] else
                                     L("キーを保存できなかったため、Sakana AI は自動になっていません。", "The key could not be saved, so Sakana AI is not automatic."), parent=owner())
                return
            sakana["keys"] += 1
            due["sakana"] = time.monotonic() + SAKANA_EVERY
            state[key] = got
        cfg["hand"] = [k for k in HAND if (k in cfg["hand"] if k != key else how == "hand")]
        cfg[key] = how == "auto"
        left = forget(key) if how == "hand" else {}
        if key == "antigravity" and how == "auto":
            state[key] = {"code": "agy_waiting"}
            start_agy("click")
        if key == "sakana":
            save_rest()
        changed()
        if left:
            messagebox.showinfo(APP, "\n\n".join(kept(left)), parent=owner())
        if ask and how == "hand":
            edit_manual(key)

    def drop_key():
        """Sakana AI がオフなのに残っているキーを消す"""
        if left := forget("sakana"):
            messagebox.showinfo(APP, "\n\n".join(kept(left)), parent=owner())

    def forget(key):
        """自動で読むために置いたファイルを消す。返すものは unlink_claude と同じ"""
        return {str(p): "busy" for p in delete(data_files(OWN_FILES[key]))}

    def toggle_ask(key):
        """Antigravity と Sakana AI のスイッチ。オンにするときは、先に説明の窓を出す"""
        if key in cfg["hand"]:
            return toggle_hand(key)
        if not cfg[key]:
            return ask_first(key, lambda *a: adopt(key, *a))
        if key == "sakana" and not messagebox.askokcancel(APP, L(
                "この PC に保存した API キーを消し、Sakana AI の欄を消します。\n\nキーそのものは、Sakana AI のほうに残ります。使わないなら、キーを作ったページで削除してください。",
                "This deletes the API key saved on this PC and hides the Sakana AI card.\n\nThe key itself still exists at Sakana AI. If you no longer need it, delete it on the page where you made it."), parent=owner()):
            return
        cfg[key] = False
        left = forget(key)
        changed()
        if left:
            messagebox.showinfo(APP, "\n\n".join(kept(left)), parent=owner())

    def agreed(key):
        """Claude か Codex を、設定でオンにする前の確認。最初の窓と同じ短い説明を出す"""
        name = SERVICES[key]
        return messagebox.askokcancel(L(f"{name} を自動で表示", f"Show {name} automatically"), short_note(key, True) + "\n\n" + L(
            f"何を読み、何を書き、何を起動するかは、設定の {name} の「詳しく」に書いてあります。", f"\"Details\" under {name} in the settings lists what is read, written and started."), parent=owner())

    def link():
        if agreed("claude"):
            cfg["claude"] = True
            connect()
            changed("local")

    def toggle_codex():
        if cfg["codex"] or agreed("codex"):
            cfg["codex"] = not cfg["codex"]
            changed("codex")

    def toggle_hand(key):
        cfg["hand"] = [k for k in HAND if (k in cfg["hand"]) != (k == key)]
        changed()
        if key in cfg["hand"]:
            edit_manual(key)
        elif key in editing:
            editing[key][0].destroy()

    def disconnect():
        title = L("Claude の連携を外す", "Unlink Claude")
        if not messagebox.askokcancel(title, L("Claude Code に置いた mod と、mod が書いた記録（claude.json）を消し、Claude の欄を消します。",
                                               "This deletes the mod in Claude Code and the file it writes (claude.json), and hides the Claude card."), parent=owner()):
            return
        cfg["claude"] = False
        left = unlink_claude(cfg)
        changed()
        text = [] if "busy" in left.values() else [
            L("外しました。開いたままの Claude Code のセッションは、開き直すまで mod を覚えていることがあります。",
              "Unlinked. Claude Code sessions that are still open may keep the mod until you restart them.")]
        messagebox.showinfo(title, "\n\n".join(text + kept(left)), parent=owner())

    def kept(left):
        """unlink_claude などで残ったものの知らせ"""
        out = []
        for reason, text in (("busy", L("使用中のため、次のものを消せませんでした。少し待ってからもう一度試すか、手で消してください。",
                                        "These could not be deleted because they are in use. Please try again in a moment, or delete them yourself.")),
                             ("other", L("ほかのファイルが入っているため、次のフォルダーは残しました。", "These folders were kept because they hold other files."))):
            names = [tilde(p) for p, why in left.items() if why == reason]
            if names:
                out.append("\n".join([text, *names]))
        return out

    def keep():
        """設定で変えたら保存する。最初の窓では「はじめる」まで何も書かない"""
        if settings["w"] is not None:
            save_config()

    def choose_claude():
        picked = filedialog.askdirectory(parent=owner(), title=L("Claude のフォルダー（ふつうは .claude）", "Claude folder (usually .claude)"), initialdir=str(HOME), mustexist=True)
        if not picked or not os.path.isdir(picked):
            return
        new = "" if Path(picked) == HOME / ".claude" and not os.environ.get("CLAUDE_CONFIG_DIR") else str(Path(picked))
        if cfg["claude"]:
            place = tilde(Path(picked).joinpath(*MOD_DIR))
            if not messagebox.askokcancel(APP, L(f"mod を {place} に置き直します。", f"This moves the mod to {place}."), parent=owner()):
                return
            left = unlink_claude(cfg)
            cfg["claude_dir"] = new
            connect()
            changed("local")
            if left:
                messagebox.showinfo(APP, "\n\n".join(kept(left)), parent=owner())
        else:
            cfg["claude_dir"] = new
            keep()

    def choose_codex():
        picked = filedialog.askopenfilename(parent=owner(), title=L("codex.exe か codex.cmd を選ぶ", "Choose codex.exe or codex.cmd"), filetypes=[("Codex", "codex*.exe codex*.cmd codex*.bat")])
        if not picked:
            return
        if not is_codex(Path(picked)):
            messagebox.showerror(APP, L("名前が codex で始まる .exe か .cmd を選んでください。", "Please choose an .exe or .cmd whose name starts with codex."), parent=owner())
            return
        cfg["codex_path"] = str(Path(picked))
        looked.clear()
        changed("codex") if cfg["codex"] else keep()

    def choose_agy(parent=None):
        """agy.exe を選んでもらう。選べたら True"""
        picked = filedialog.askopenfilename(parent=parent or owner(), title=L("agy.exe を選ぶ", "Choose agy.exe"), filetypes=[("agy", "agy.exe")])
        if not picked:
            return False
        if not is_agy(Path(picked)):
            messagebox.showerror(APP, L("agy.exe を選んでください。", "Please choose agy.exe."), parent=parent or owner())
            return False
        cfg["agy_path"] = str(Path(picked))
        looked.clear()
        keep()
        if cfg["antigravity"]:
            start_agy("click")
        return True

    def set_words(choice):
        """言語を変える。開いている窓も、その場で書き直す"""
        cfg["language"] = choice
        set_language(choice)
        keep()
        close_menu()
        pop_hide()
        render()
        paint()
        for _, again in list(editing.values()):
            again()

    def language_row():
        return {"kind": "pick", "id": "language", "title": L("言語 (Language)", "Language (言語)"), "value": cfg["language"], "cell": 60,
                "choices": (("auto", L("自動", "Auto")), *LANGUAGES.items()), "act": set_words}

    def set_view(key, value):
        cfg[key] = value
        save_config()
        if key == "on_top":
            screen["over"] = None
            root.attributes("-topmost", value)
        else:
            place()
        render()
        paint()

    def reset_order():
        cfg["order"] = []
        save_config()
        render()

    def open_folder():
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        os.startfile(str(DATA_DIR))

    def settings_rows():
        def notes(key, place, missing):
            """見つかった場所と、今の状態の説明"""
            if code[key] in ("", "loading"):
                return place
            return (place if code[key] != missing else []) + [(explain(code[key], state[key].get("detail", ""))[1], "dim")]

        code = {key: state[key]["code"] if cfg[key] else "" for key in state}
        buttons = [(L("入力", "Enter"), lambda: edit_manual("claude"))] if code["claude"] not in ("", "loading") else []
        if code["claude"] == "unlinked":
            buttons.append((L("連携する", "Link"), link))
        rows = [
            {"kind": "head", "title": L("表示", "Display")},
            language_row(),
            {"kind": "pick", "id": "width", "title": L("大きさ", "Size"), "value": cfg["width"], "act": lambda v: set_view("width", v),
             "choices": ((120, L("小", "S")), (160, L("中", "M")), (200, L("大", "L")))},
            {"kind": "pick", "id": "edge", "title": L("位置", "Position"), "value": cfg["edge"], "act": lambda v: set_view("edge", v),
             "choices": (("left", L("左", "Left")), ("right", L("右", "Right")))},
            {"kind": "switch", "id": "on_top", "title": L("いつも手前に表示", "Always on top"), "value": cfg["on_top"], "act": lambda: set_view("on_top", not cfg["on_top"])},
            {"kind": "button", "id": "order", "title": L("並び順", "Order"), "notes": [(L("欄はドラッグで並べ替えられます。", "Drag the cards to change their order."), "dim")],
             "buttons": [(L("元に戻す", "Reset"), reset_order)] if cfg["order"] else []},
            {"kind": "text", "px": 11.5, "title": reading_text()},
            {"kind": "head", "title": L("自動で表示", "Shown automatically")},
            {"kind": "switch", "id": "claude", "title": "Claude", "value": cfg["claude"], "act": disconnect if cfg["claude"] else link, "buttons": buttons,
             "notes": notes("claude", claude_notes(), "no_folder"), "about": about_claude()},
            *([{"kind": "button", "id": "reload", "title": RELOAD, "buttons": [(L("コピー", "Copy"), copy_reload)]}] if code["claude"] == "waiting" else []),
            {"kind": "button", "id": "claude_dir", "title": L("Claude の場所", "Claude folder"), "buttons": [(L("フォルダー…", "Change…"), choose_claude)]}]
        if linked(cfg) or cfg["mod_dirs"] or CLAUDE_FILE.exists():
            rows.append({"kind": "button", "id": "mod", "title": L("Claude Code に置いた mod", "Mod in Claude Code"), "buttons": [(L("連携を外す", "Unlink"), disconnect)],
                         "notes": [] if cfg["claude"] else [(L("Claude はオフですが、mod かその記録が残っています。「連携を外す」で消せます。",
                                                              "Claude is off, but the mod or its file is still there. Press \"Unlink\" to delete it."), "sub")]})
        rows += [
            {"kind": "switch", "id": "codex", "title": "Codex", "value": cfg["codex"], "act": toggle_codex, "notes": notes("codex", codex_notes(), "no_codex"),
             "buttons": places("codex"), "about": about_codex()}]
        hand_row = lambda k: {"kind": "switch", "id": k, "title": SERVICES[k], "value": k in cfg["hand"], "act": lambda: toggle_hand(k),
                              "buttons": [(L("入力", "Enter"), lambda: edit_manual(k))] if k in cfg["hand"] else []}
        for k in ("antigravity", "sakana"):
            hand = k in cfg["hand"]
            buttons = [(L("自動にする…", "Automatic…"), lambda k=k: ask_first(k, lambda *a: adopt(k, *a)))] if hand else steps(k)[:1]
            if cfg[k] and code[k] not in ("", "loading", *KEY_CODES):
                buttons.append((L("入力", "Enter"), lambda k=k: edit_manual(k)))
            place = agy_notes() if k == "antigravity" and cfg[k] else [(short_note(k, "hand" if hand else cfg[k]), "sub")]
            rows.append({**hand_row(k), "title": shown_name(k, hand), "value": hand or cfg[k], "act": lambda k=k: toggle_ask(k), "buttons": [*hand_row(k)["buttons"], *buttons],
                         "notes": notes(k, place, "no_agy"), "about": "" if hand else about[k]()})
            if k == "sakana" and not cfg[k] and KEY_FILE.exists():  # 設定が壊れたあとなど
                rows.append({"kind": "button", "id": "key", "title": L("保存した API キー", "Saved API key"), "buttons": [(L("消す", "Delete"), drop_key)],
                             "notes": [(L("Sakana AI は自動ではありませんが、前に保存したキーが残っています。", "Sakana AI is not automatic, but a key saved earlier is still there."), "sub")]})
            if k == "antigravity" and cfg[k] and (cfg["agy_path"] or code[k] in ("no_agy", "agy_old")):
                rows.append({"kind": "button", "id": "agy", "title": L("agy の場所", "Where agy is"),
                             "buttons": [(L("選ぶ…", "Choose…"), choose_agy), (L("入れ方…", "Install…"), lambda: webbrowser.open(AGY_PAGE))]})
        rows += [{"kind": "head", "title": L("手で入力", "Typed by hand")},
                 {"kind": "text", "px": 11.5, "title": L("この2つには、使用量を自動で読む公式の方法がありません。", "There is no official way to read the usage of these two automatically.")},
                 *(hand_row(k) for k in HAND if k not in AUTO),
                 {"kind": "text", "px": 11.5, "title": L("Antigravity と Sakana AI も、上のスイッチを押すと手入力を選べます。", "Antigravity and Sakana AI can be typed too: press their switch above.")}]
        rows.append({"kind": "links", "links": [(L("保存先のフォルダー", "Data folder"), open_folder), (L("すべて消して終了", "Remove everything and quit"), remove_all)]})
        rows.append(unofficial())
        return rows

    def open_settings():
        if welcomed["w"] is not None and welcomed["w"].winfo_exists():  # 最初の窓が出ている間は、そちらで選ぶ
            welcomed["w"].lift()
            welcomed["w"].focus_force()
            return
        if settings["w"] is not None and settings["w"].winfo_exists():
            settings["w"].lift()
            settings["w"].focus_force()
            return
        settings["w"], settings["draw"] = scroll_window(lambda: L(f"{APP} の設定", f"{APP} settings"), 380, settings_rows)

    def welcome():
        """最初の窓。「はじめる」を押すまで、何も読まず、何も起動せず、何も書かない。通信も、Sakana AI の窓で接続を押したときだけ"""
        typed, more = set(), []  # 手で入力するもの / 「追加…」を押したか
        want = {k: False for k in AUTO}  # Antigravity と Sakana AI は、選んだあとは adopt に渡すもの (how, secret, got)

        def flip(key):
            if key in HAND and not want[key]:
                return ask_first(key, lambda *a: (want.update({key: a}), draw()))
            want[key] = not want[key]

        def rows():
            on = {k: v[0] if isinstance(v, tuple) else v for k, v in want.items()}
            return [
                {"kind": "text", "title": L("AI サービスの上限までどれくらい使ったかを、画面の端に輪で表示します。", "Shows how much of your AI plan limits you have used, as rings at the edge of the screen."),
                 "px": 14.5, "col": "ink"},
                {"kind": "text", "title": L("数字は使った割合、白い目盛りは時間の経過です。ほかの窓は、パネルの幅だけ狭くなります。終了は、下の ••• から。",
                                          "The number is how much you used, the white tick how much time has passed. Other windows get narrower by the width of the panel. To quit, press ••• at its bottom.")},
                language_row(),
                {"kind": "head", "title": L("自動で表示", "Shown automatically")},
                *({"kind": "switch", "id": k, "title": shown_name(k, on[k] == "hand"), "value": bool(on[k]), "act": lambda k=k: flip(k), "notes": [(short_note(k, on[k]), "sub")],
                   "buttons": places(k), "about": "" if on[k] == "hand" else about[k]()} for k in AUTO),
                *([{"kind": "head", "title": L("手で入力", "Typed by hand")},
                   *({"kind": "switch", "id": k, "title": SERVICES[k], "value": k in typed, "act": lambda k=k: typed.symmetric_difference_update({k})} for k in HAND if k not in AUTO)] if more else
                  [{"kind": "button", "id": "more", "title": L("Gemini と ChatGPT", "Gemini and ChatGPT"), "buttons": [(L("追加…", "Add…"), lambda: more.append(True))],
                    "notes": [(L("自動では読めないので、数字を手で入力します。", "These cannot be read automatically. You type the figures."), "sub")]}]),
                unofficial()]

        def start():
            cfg.update(claude=want["claude"], codex=want["codex"], hand=[k for k in HAND if k in typed])
            d.destroy()
            if "ask" in editing:
                editing["ask"][0].destroy()
            if cfg["claude"]:
                connect()
            changed()
            for key in ("antigravity", "sakana"):
                if want[key]:
                    adopt(key, *want[key], ask=False)
            if empty := [k for k in sorted_keys() if k in cfg["hand"] and not hand_rows(manual.get(k))]:
                edit_manual(empty[0])  # すぐに入れられるように。残りは、欄をダブルクリックして入れる

        def foot(g, s, w, y):
            text = L("動くのは、選んだものだけです。\nあとから設定で変えられます。", "Only what you choose runs.\nYou can change it later in the settings.")
            for i, line in enumerate(g.wrap(text, F_JP, 11, w - 160)):
                g.text(24, y - 8 + i * 16, line, F_JP, 11, COL["dim"])
            g.rrect(w - 24 - 96, y - 17, 96, 34, 9, "#FFFFFF" if s.hot == "start" else COL["ink"])
            g.text(w - 24 - 48, y, L("はじめる", "Start"), F_JP, 13, "#111113", "c")
            s.hits.append((w - 24 - 96, y - 17, 96, 34, "start", start))

        d, draw = scroll_window(lambda: L(f"{APP} 尺時計", f"{APP}"), 440, rows, foot)
        welcomed["w"] = d

    def remove_all():
        if not messagebox.askokcancel(
                L("すべて消して終了", "Remove everything and quit"),
                L(f"{APP} が書いたものをすべて消して終了します。\n\n・Claude Code に置いた mod\n・~\\.shakudokei の設定、数字、記録と、Sakana AI の API キー\n・Codex と agy の作業用の一時フォルダー\n\n"
                  "元には戻せません。このプログラムのファイルは残ります。不要なら、あとで削除してください。",
                  f"This deletes everything {APP} has written, then quits.\n\n- the mod in Claude Code\n- settings, figures, logs and the Sakana AI key in ~\\.shakudokei\n- temporary folders used for Codex and agy\n\n"
                  "This cannot be undone. The program file itself stays; delete it yourself afterwards."), parent=owner(), icon="warning", default="cancel"):
            return
        global _sealed
        finish()
        left = unlink_claude(cfg)
        _sealed = True
        tidy_temp(True)
        left |= {str(DATA_DIR): why} if (why := tidy_data()) else {}
        if left:
            messagebox.showinfo(APP, "\n\n".join(kept(left)), parent=owner())
        root.destroy()

    # ---- 読み取り（別スレッドで行い、画面が固まらないようにする）
    # local: この PC 内の記録（5秒おき）/ claude: ターミナル版の Claude Code（5分おき）/ codex: Codex 本体（5分おきと、使ったあと）
    # antigravity: agy（使ったあとだけ。時間では動かさない）/ sakana: Sakana AI（10分おき）
    busy = {}

    def work(lane, cfg):
        """読んだ結果を results に入れる。cfg は始めたときの写し"""
        res = {}
        try:
            if lane == "codex":
                res["codex"] = read_codex(cfg)
            elif lane == "claude":
                last = read_claude(cfg)
                age = CLAUDE_EVERY if last.get("early") else abs(time.time() - last.get("at", 0))
                if age < ((MINUTE if terminal["force"] else 0) if last.get("at") == terminal["at"] else CLAUDE_EVERY):  # mod が書いたばかりなら聞かない
                    res["next"] = CLAUDE_EVERY - age
                else:
                    exe = CLAUDE_FILE.exists() and find_claude()
                    res["limits"] = ask_claude(exe, cfg["claude_dir"]) if exe else False
            elif lane == "antigravity":
                res["agy"] = ask_agy(cfg["agy"])
            elif lane == "sakana":
                res["keys"], secret = sakana["keys"], load_key()
                res["sakana"] = ask_sakana(secret) if secret else {"code": "no_key"}
            else:
                if cfg["claude"]:
                    res["claude"] = read_claude(cfg)
                if cfg["codex"]:
                    res["used"] = next(iter(codex_files()), (0,))[0]
                if cfg["antigravity"]:
                    res["turn"], res["has_agy"] = last_turn(), bool(find_agy(cfg))
        except Exception as e:
            log_error(f"{lane}: {type(e).__name__}\n{traceback.format_exc()}")
        results.put((lane, res))

    def refresh(force=False):
        now = time.monotonic()
        for lane, every, on in (("local", 5, cfg["claude"] or cfg["codex"] or cfg["antigravity"]), ("claude", CLAUDE_EVERY, cfg["claude"]), ("codex", CODEX_EVERY, cfg["codex"]),
                                ("sakana", SAKANA_EVERY, cfg["sakana"])):
            if not on or lane in busy or closing.is_set() or not (force or now >= due[lane]):
                continue
            if lane == "sakana" and (now < sakana["until"] or now - sakana["asked"] < SAKANA_GAP):
                continue
            due[lane] = now + every
            if lane == "codex":
                codex.update(asked=now, seen=None)
            if lane == "claude":
                terminal.update(asked=now, force=force)
            if lane == "sakana":
                sakana["asked"] = now
                save_rest()
            busy[lane] = threading.Thread(target=work, args=(lane, dict(cfg)), daemon=True)
            busy[lane].start()

    def start_agy(why):
        """動かしてよいときだけ agy を動かす。why は "use" 使ったあと / "refresh" 今すぐ更新 / "click" 同意か、もう一度確認。動かさないときは、理由を返す"""
        now, s = time.time(), state["antigravity"]
        if not cfg["antigravity"] or closing.is_set() or "antigravity" in busy:
            return "off"
        if agy["asked"] > now + MINUTE:  # PC の時計が進んでいた間に動かした
            agy["asked"] = 0
        if why != "click":
            if int(agy["turn"]) <= agy["asked"]:
                return "same"
            if abs(now - agy["asked"]) < AGY_GAP:
                return "soon"
            if s["code"] in AGY_STOP or (why == "use" and (now - agy["turn"] < AGY_QUIET or idle() > AGY_HERE)):
                return "wait"
        exe, day = find_agy(cfg), f"{dt.date.today()}"
        runs = agy["runs"] if agy["day"] == day else 0
        code = "" if exe and runs < AGY_DAY else "agy_cap" if exe else "no_agy"
        state["antigravity"] = {**s, "code": code or (s["code"] if s.get("windows") else "loading")}
        if not code:
            agy.update(asked=int(now), day=day, runs=runs + 1)
            save_agy()  # 途中で止まっても、動かした回数と時刻が残るように、先に書く
            busy["antigravity"] = threading.Thread(target=work, args=("antigravity", {"agy": exe}), daemon=True)
            busy["antigravity"].start()
        return code

    def save_agy():
        s = state["antigravity"]
        try:
            save_json(AGY_FILE, {"asked": agy["asked"], "day": agy["day"], "runs": agy["runs"], "code": s["code"], "at": s.get("at", 0), "windows": s.get("windows") or []})
        except OSError as e:
            log_error(f"antigravity.json not saved: {type(e).__name__}")

    def take_agy(res):
        s = state["antigravity"]
        if "turn" in res:
            agy["turn"] = res["turn"]
            agy["since"] = 0.0 if int(agy["turn"]) <= agy["asked"] else agy["since"] or time.time()
            if not res["has_agy"] and "antigravity" not in busy:
                state["antigravity"] = {**s, "code": "no_agy"}
            elif s["code"] == "no_agy" or (s["code"] == "agy_cap" and agy["day"] != f"{dt.date.today()}"):
                state["antigravity"] = {**s, "code": "" if s.get("windows") else "agy_waiting"}
            if res["has_agy"]:
                start_agy("use")
        else:
            got = res.get("agy") or {"code": "agy_failed"}
            state["antigravity"] = {**s, **got} if got["code"] else {**got, "at": int(time.time())}  # 聞けなかったときは、前の数字を時刻と一緒に残す
            save_agy()

    def note_sakana(code):
        """聞いた時刻と、多すぎると言われたあとの休みを覚える"""
        sakana["asked"] = time.monotonic()
        if code == "sakana_busy":
            sakana["until"] = sakana["asked"] + SAKANA_REST
        save_rest()

    def save_rest():
        """開き直しても、聞きすぎないようにする"""
        if cfg["sakana"]:
            ahead = time.time() - time.monotonic()
            try:
                save_json(REST_FILE, {"asked": int(sakana["asked"] + ahead), "until": int(max(0, sakana["until"] + ahead)) if sakana["until"] else 0})
            except OSError as e:
                log_error(f"sakana.json not saved: {type(e).__name__}")

    def take_sakana(got):
        note_sakana(got["code"])
        old = state["sakana"]
        state["sakana"] = got if got["code"] in SAKANA_FINE else {**old, **got}  # 聞けなかったときは、前の数字を時刻と一緒に残す
        if got["code"] == "sakana_busy":
            due["sakana"] = sakana["until"]
        if got["code"] in KEY_CODES:  # 次は、キーを入れ直すか「今すぐ更新」を押したとき
            due["sakana"] = math.inf

    def take(lane, res):
        """読んだ結果を state に移す"""
        if cfg["claude"] and res.get("claude") and res["claude"]["code"] != "loading":
            asking = "claude" in busy and time.monotonic() - terminal["asked"] < CLAUDE_WAIT
            state["claude"] = {"code": "loading"} if asking and res["claude"]["code"] == "waiting" else res["claude"]
        if cfg["claude"] and lane == "claude":
            take_terminal(res)
        if cfg["antigravity"] and ("turn" in res or lane == "antigravity"):
            take_agy(res)
        if cfg["sakana"] and "sakana" in res and res["keys"] == sakana["keys"]:  # 聞いている間に入れ直したキーには、前のキーの返事を使わない
            take_sakana(res["sakana"])
        if cfg["codex"] and "used" in res:
            if codex["seen"] is None:
                codex["seen"] = res["used"]
            elif res["used"] != codex["seen"] and codex["fails"] < 3:  # Codex が使われたら、次の5分を待たずに聞く
                due["codex"] = min(due["codex"], codex["asked"] + CODEX_GAP)
        if cfg["codex"] and "codex" in res:
            new, old = res["codex"], state["codex"]
            codex["fails"] = codex["fails"] + 1 if new["code"] else 0
            if new["code"] and old.get("windows") and old["at"] >= new["at"]:  # 聞けなかったときは、前に聞いた値か記録の、新しいほうを残す
                new = {**new, "windows": old["windows"], "at": old["at"]}
            if codex["fails"] in (1, 2):
                due["codex"] = time.monotonic() + CODEX_GAP
            state["codex"] = new

    def take_terminal(res):
        """ターミナル版から得た数字は、mod と同じ claude.json に書く。連携を外したあとに届いたものは書かない"""
        now, limits = time.monotonic(), res.get("limits")
        due["local"] = 0.0
        if "next" in res:
            due["claude"] = now + res["next"]
        elif limits is False:  # サインインしていないか、入っていない。次は「今すぐ更新」か、開き直したとき
            terminal["ok"], due["claude"] = False, math.inf
        elif limits is None:
            terminal["fails"] += 1
            due["claude"] = now + (5, 10, 30)[min(terminal["fails"], 3) - 1] * MINUTE
        elif CLAUDE_FILE.exists():
            terminal.update(ok=True, fails=0, at=int(time.time()))
            try:
                save_json(CLAUDE_FILE, {"written_at": terminal["at"], "rate_limits": limits})
            except OSError as e:
                log_error(f"claude.json not saved: {type(e).__name__}")

    shown = [None]

    def poll():
        try:
            if kernel32.WaitForSingleObject(signal, 0) == 0:
                show_yourself()
            while not results.empty():
                lane, res = results.get()
                busy.pop(lane, None)
                take(lane, res)
            # 見た目が変わったときだけ描く（「あと3時間」などは、1分おきの描き直しで進む）
            now = (time.strftime("%H:%M"), json.dumps(state, sort_keys=True))
            if now != shown[0]:
                shown[0] = now
                render()
            refresh()
        finally:
            root.after(500, poll)

    def finish():
        """動いている Codex と agy を片づけ、確保した画面の端を返す"""
        closing.set()
        root.withdraw()
        appbar.remove()
        for lane in ("codex", "antigravity"):
            if lane in busy:
                busy[lane].join(8)

    def quit_app():
        finish()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", quit_app)
    tidy_temp()
    if cfg["claude"]:
        try:
            renew_mod(cfg)
        except OSError as e:
            log_error(f"mod: {type(e).__name__}")
    if cfg["antigravity"]:
        saved, state["antigravity"] = load_agy()
        agy.update(saved)
    if cfg["sakana"]:
        since, rest = load_rest()
        sakana["asked"] = time.monotonic() - since
        if rest:
            due["sakana"] = sakana["until"] = time.monotonic() + rest
            state["sakana"] = {"code": "sakana_busy"}
    screen["now"] = display_now()
    place()
    if front and user32.GetForegroundWindow() == outer(root):
        user32.SetForegroundWindow(front)  # 開いたときに、使っていた画面から入力を奪わない
    render()
    refresh(True)
    poll()
    watch()
    if not (config_ok and manual_ok):
        about_key = "" if cfg["sakana"] or not KEY_FILE.exists() else "\n\n" + L("保存した Sakana AI の API キーは残っています。使わないなら、設定で消せます。", "Your saved Sakana AI key is still there. If you do not need it, delete it in the settings.")
        root.after(100, lambda: messagebox.showwarning(APP, L("読めない設定ファイルがあったため、名前に .bad を付けて残し、最初の状態に戻しました。\n\n~\\.shakudokei",
                                                              "A settings file could not be read. It was kept with .bad added to its name, and the defaults are used.\n\n~\\.shakudokei") + about_key, parent=root))
    if first_run or not config_ok:
        welcome()
    try:
        root.mainloop()
    finally:
        closing.set()
        appbar.remove()


if __name__ == "__main__":
    try:
        run()
    except Exception:
        failure = traceback.format_exc()
        log_error(failure)
        shown, log = mask(failure)[-900:], tilde(LOG_FILE)
        alert(L(f"{APP} を起動できませんでした。\n\n{shown}\n\n記録: {log}", f"{APP} could not start.\n\n{shown}\n\nLog: {log}"))
