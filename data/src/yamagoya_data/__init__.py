"""関東の山小屋データセットを作る CLI。"""


class StopError(Exception):
    """処理を止める理由。CLI は理由を標準エラーに出し、終了コード1で終える。"""
