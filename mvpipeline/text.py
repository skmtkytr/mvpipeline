"""台本テキストをテロップ単位へ分割する(系統A)。

句点(。!?)で文に割り、各文を1クリップ=1テロップにする。改行も区切り。
読点(、)分割は任意(割りすぎ防止のため既定オフ)。句読点は文に残したまま表示する。
"""

from __future__ import annotations

_SENT_END = "。．！？!?"
_COMMA = "、，,"


def split_units(lines: list[str], split_comma: bool = False) -> list[str]:
    """行リスト -> テロップ単位リスト。各行を句点(+任意で読点)で分割する。"""
    breakers = _SENT_END + (_COMMA if split_comma else "")
    units: list[str] = []
    for line in lines:
        buf = ""
        for ch in line:
            buf += ch
            if ch in breakers:
                token = buf.strip()
                if token:
                    units.append(token)
                buf = ""
        token = buf.strip()
        if token:
            units.append(token)
    return units
