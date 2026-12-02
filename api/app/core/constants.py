"""业务常量：六环节、图表配色、状态白名单。"""

STAGES: list[tuple[str, str, str]] = [
    ("origin", "原材料产地", "#0f6b57"),
    ("supply", "供应渠道", "#2f9179"),
    ("manufacture", "生产厂家", "#4fae93"),
    ("distribution", "销售渠道", "#75c3ac"),
    ("retail", "零售店", "#9ed6c5"),
    ("user", "用户手中", "#c6e8dd"),
]

STAGE_KEYS = {item[0] for item in STAGES}

STAGE_LABELS = {item[0]: item[1] for item in STAGES}

CATEGORY_COLORS = ["#0f6b57", "#2f9179", "#75c3ac", "#d7a45c", "#c9d0d8"]

SCAN_CHANNELS: list[tuple[str, str]] = [
    ("微信扫一扫", "#0f6b57"),
    ("支付宝扫码", "#2f9179"),
    ("手动输入", "#75c3ac"),
    ("小程序内查询", "#d7a45c"),
]

CERT_STATUS_VALUES = {"valid", "expiring", "expired"}
BATCH_STATUS_VALUES = {"active", "done", "risk", "pending"}
CODE_STATUS_VALUES = {"idle", "active", "scanned", "risk"}
