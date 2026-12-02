"""首次启动写入示例数据；库中已有商品时自动跳过，可安全重复执行。"""

from __future__ import annotations

import logging
from datetime import date, datetime, timedelta
from urllib.parse import quote

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.time import now_local, today_local
from app.models.batch import Batch
from app.models.code import TraceCode
from app.models.ops import (
    Alert,
    Anomaly,
    ChannelStat,
    DailyStat,
    HourlyStat,
    PlatformSetting,
    RegionStat,
)
from app.models.trace import Entity, TraceCertificate, TraceNode, TraceProduct

logger = logging.getLogger("liankong.seed")


def _dt(value: str) -> datetime:
    return datetime.strptime(value, "%Y-%m-%d %H:%M")


def _d(value: str) -> date:
    return date.fromisoformat(value)


def _img(prompt: str, size: str = "landscape_4_3") -> str:
    return (
        "https://trae-api-cn.mchost.guru/api/ide/v1/tool_text_to_image"
        f"?prompt={quote(prompt)}&image_size={size}"
    )


IMG = {
    "tea_product": _img(
        "premium Chinese black tea loose leaves in a matte ceramic canister, minimal product photography, soft natural light, warm neutral gray background, top view",
        "square",
    ),
    "milk_product": _img(
        "chilled fresh milk in a glass bottle with minimal white label, condensation droplets, soft studio light, clean light gray background",
        "square",
    ),
    "rice_product": _img(
        "premium white rice in a linen sack with a wooden scoop, minimal food product photography, soft daylight, neutral gray background",
        "square",
    ),
    "tea_garden": _img(
        "terraced tea plantation on a misty mountain at sunrise, lush green hills, aerial view, cinematic soft light"
    ),
    "dairy_farm": _img(
        "modern dairy farm pasture with cows grazing at golden hour, clean green grassland, wide landscape, natural light"
    ),
    "rice_paddy": _img(
        "golden rice paddy field ready for harvest in northeast China, clear sky, wide landscape, warm afternoon light"
    ),
    "factory": _img(
        "modern clean food factory production line, stainless steel equipment, workers in white uniforms, bright sterile lighting"
    ),
    "cold_chain": _img(
        "refrigerated logistics truck driving on a highway at dawn, clean minimal photography, cool tones"
    ),
    "warehouse": _img(
        "modern logistics warehouse interior with organized pallets and tall shelves, bright clean lighting, wide angle"
    ),
    "retail": _img(
        "upscale retail grocery store shelf display with warm lighting, clean minimal interior, shallow depth of field"
    ),
    "doorstep": _img(
        "cardboard parcel box on a doorstep with soft morning light, minimal composition, neutral background"
    ),
}

ENTITY_DEFS = [
    {
        "id": "e-tea-origin",
        "name": "双江勐库古茶山 3 号茶园",
        "role": "原料主体",
        "stage": "origin",
        "credit_code": "91530925MA6K8T2X1A",
        "address": "云南省临沧市双江县勐库镇冰岛村",
        "contact": "李扎妥",
        "phone": "0883-7892101",
        "tags": ["古树茶园", "地理标志"],
        "verified": True,
        "product_count": 1,
        "joined_at": "2023-04-18",
    },
    {
        "id": "e-tea-supply",
        "name": "双江春山茶叶专业合作社",
        "role": "供应渠道",
        "stage": "supply",
        "credit_code": "93530925MA6P4Q7L2B",
        "address": "云南省临沧市双江县勐库镇茶叶初制园区 6 号",
        "contact": "俸国华",
        "phone": "0883-7893366",
        "tags": ["初制加工", "合作社"],
        "verified": True,
        "product_count": 1,
        "joined_at": "2022-09-06",
    },
    {
        "id": "e-tea-mfg",
        "name": "临沧山野纪茶业有限公司",
        "role": "生产厂家",
        "stage": "manufacture",
        "credit_code": "91530902MA6N7R8T3C",
        "address": "云南省临沧市临翔区生物产业园区 3 栋",
        "contact": "张应红",
        "phone": "0883-2168800",
        "tags": ["SC 生产许可", "HACCP"],
        "verified": True,
        "product_count": 1,
        "joined_at": "2024-01-22",
    },
    {
        "id": "e-tea-dist",
        "name": "昆明云岭商贸有限公司",
        "role": "销售渠道",
        "stage": "distribution",
        "credit_code": "91530102MA6L9W2K4D",
        "address": "云南省昆明市五华区物流园 8 号库",
        "contact": "杨女士",
        "phone": "0871-65123388",
        "tags": ["区域分拨", "常温仓储"],
        "verified": True,
        "product_count": 1,
        "joined_at": "2024-06-11",
    },
    {
        "id": "e-tea-retail",
        "name": "山野纪体验店 · 杭州湖滨 in77",
        "role": "零售终端",
        "stage": "retail",
        "credit_code": "91330102MA2H6P9R5E",
        "address": "浙江省杭州市上城区湖滨路 28 号 in77 B1",
        "contact": "周先生",
        "phone": "0571-87012366",
        "tags": ["品牌直营", "支持验真"],
        "verified": True,
        "product_count": 1,
        "joined_at": "2025-03-15",
    },
    {
        "id": "e-milk-origin",
        "name": "呼伦贝尔雪山牧场",
        "role": "原料主体",
        "stage": "origin",
        "credit_code": "91150724MA0Q3F6N7F",
        "address": "内蒙古自治区呼伦贝尔市额尔古纳市黑山头镇",
        "contact": "巴特尔",
        "phone": "0470-6821200",
        "tags": ["自有牧场", "生鲜乳基地"],
        "verified": True,
        "product_count": 1,
        "joined_at": "2023-08-09",
    },
    {
        "id": "e-milk-supply",
        "name": "呼伦贝尔绿源奶业合作社",
        "role": "供应渠道",
        "stage": "supply",
        "credit_code": "93150724MA0R8H2J6G",
        "address": "内蒙古自治区呼伦贝尔市额尔古纳市工业园区",
        "contact": "乌兰",
        "phone": "0470-6825566",
        "tags": ["冷链集运", "生鲜乳收购"],
        "verified": True,
        "product_count": 1,
        "joined_at": "2022-11-23",
    },
    {
        "id": "e-milk-mfg",
        "name": "雪山乳业有限公司",
        "role": "生产厂家",
        "stage": "manufacture",
        "credit_code": "91150100MA0M5T7C8H",
        "address": "内蒙古自治区呼和浩特市和林格尔乳业开发区",
        "contact": "赵主管",
        "phone": "0471-7398800",
        "tags": ["巴氏杀菌", "SC 生产许可"],
        "verified": True,
        "product_count": 1,
        "joined_at": "2021-05-17",
    },
    {
        "id": "e-milk-dist",
        "name": "雪山乳业华北冷链分拨中心",
        "role": "销售渠道",
        "stage": "distribution",
        "credit_code": "91110105MA01Y4K9J2",
        "address": "北京市朝阳区冷链物流园 3 号库",
        "contact": "刘女士",
        "phone": "010-85321100",
        "tags": ["全程冷链", "A 级物流"],
        "verified": True,
        "product_count": 1,
        "joined_at": "2024-03-28",
    },
    {
        "id": "e-milk-retail",
        "name": "永辉超市 · 杭州西湖店",
        "role": "零售终端",
        "stage": "retail",
        "credit_code": "91330106MA2B7Q1W3E",
        "address": "浙江省杭州市西湖区文三路 288 号 B1",
        "contact": "吴女士",
        "phone": "0571-88022866",
        "tags": ["连锁商超", "支持验真"],
        "verified": True,
        "product_count": 1,
        "joined_at": "2025-01-12",
    },
    {
        "id": "e-rice-origin",
        "name": "五常市民乐水稻种植合作社",
        "role": "原料主体",
        "stage": "origin",
        "credit_code": "93230184MA1B6C8D4K",
        "address": "黑龙江省哈尔滨市五常市民乐朝鲜族乡",
        "contact": "金明洙",
        "phone": "0451-53561230",
        "tags": ["稻花香 2 号", "绿色种植"],
        "verified": True,
        "product_count": 1,
        "joined_at": "2022-10-08",
    },
    {
        "id": "e-rice-supply",
        "name": "五常金穗粮食收储有限公司",
        "role": "供应渠道",
        "stage": "supply",
        "credit_code": "91230184MA1C9E2F5L",
        "address": "黑龙江省哈尔滨市五常市粮食产业园 2 号库",
        "contact": "孙先生",
        "phone": "0451-53578899",
        "tags": ["烘干仓储", "原粮收储"],
        "verified": True,
        "product_count": 1,
        "joined_at": "2023-06-19",
    },
    {
        "id": "e-rice-mfg",
        "name": "五常稻源米业有限公司",
        "role": "生产厂家",
        "stage": "manufacture",
        "credit_code": "91230184MA1D3G7H8M",
        "address": "黑龙江省哈尔滨市五常市经济开发区 5 号",
        "contact": "王厂长",
        "phone": "0451-53582266",
        "tags": ["SC 生产许可", "色选抛光"],
        "verified": True,
        "product_count": 1,
        "joined_at": "2021-12-01",
    },
    {
        "id": "e-rice-dist",
        "name": "杭州浙粮供应链有限公司",
        "role": "销售渠道",
        "stage": "distribution",
        "credit_code": "91330106MA2E8J4K7N",
        "address": "浙江省杭州市余杭区粮食物流中心 1 号库",
        "contact": "陈女士",
        "phone": "0571-88997700",
        "tags": ["区域仓配", "粮油流通"],
        "verified": True,
        "product_count": 1,
        "joined_at": "2024-09-10",
    },
    {
        "id": "e-rice-retail",
        "name": "盒马鲜生 · 上海静安店",
        "role": "零售终端",
        "stage": "retail",
        "credit_code": "91310106MA1FY2T58R",
        "address": "上海市静安区南京西路 1688 号 B1",
        "contact": "范女士",
        "phone": "021-62881200",
        "tags": ["连锁零售", "支持验真"],
        "verified": True,
        "product_count": 1,
        "joined_at": "2025-03-15",
    },
    {
        "id": "e-extra-1",
        "name": "杭州云栖果蔬种植基地",
        "role": "原料主体",
        "stage": "origin",
        "credit_code": "92330106MA2H8K4P1C",
        "address": "浙江省杭州市西湖区双浦镇云栖路 18 号",
        "contact": "沈先生",
        "phone": "0571-87652100",
        "tags": ["绿色种植", "直采基地"],
        "verified": True,
        "product_count": 6,
        "joined_at": "2025-11-12",
    },
    {
        "id": "e-extra-2",
        "name": "嘉兴禾丰冷链物流有限公司",
        "role": "供应渠道",
        "stage": "supply",
        "credit_code": "91330402MA2CX8R63N",
        "address": "浙江省嘉兴市经开区物流园 9 号库",
        "contact": "许女士",
        "phone": "0573-82671188",
        "tags": ["全程冷链", "A 级物流"],
        "verified": True,
        "product_count": 12,
        "joined_at": "2025-08-20",
    },
    {
        "id": "e-extra-3",
        "name": "苏州鲜食代食品有限公司",
        "role": "生产厂家",
        "stage": "manufacture",
        "credit_code": "91320505MA1WQ7T92K",
        "address": "江苏省苏州市高新区食品产业园 3 号楼",
        "contact": "何先生",
        "phone": "0512-66881230",
        "tags": ["SC 生产许可", "HACCP"],
        "verified": True,
        "product_count": 9,
        "joined_at": "2024-12-03",
    },
]


def _cert(
    cert_id: str,
    name: str,
    issuer: str,
    no: str,
    issued_at: str,
    expires_at: str,
    summary: str,
    entity: str,
    stage: str,
    image: str | None = None,
) -> dict:
    return {
        "id": cert_id,
        "name": name,
        "issuer": issuer,
        "no": no,
        "issued_at": issued_at,
        "expires_at": expires_at,
        "summary": summary,
        "entity": entity,
        "stage": stage,
        "image": image,
    }


TEA_CERTS = [
    _cert(
        "cert-tea-organic",
        "有机产品认证证书",
        "中绿华夏有机产品认证中心",
        "100OP2400188",
        "2024-04-20",
        "2027-04-19",
        "认证范围：茶叶种植与加工，覆盖勐库镇 3 号古茶园，证书在有效期内。",
        "双江勐库古茶山 3 号茶园",
        "origin",
        IMG["tea_garden"],
    ),
    _cert(
        "cert-tea-sc",
        "食品生产许可证",
        "临沧市市场监督管理局",
        "SC11453090200126",
        "2023-06-15",
        "2028-06-14",
        "许可类别：茶叶及相关制品，覆盖精制、拼配与罐装生产线。",
        "临沧山野纪茶业有限公司",
        "manufacture",
        IMG["factory"],
    ),
    _cert(
        "cert-tea-report",
        "出厂检验报告",
        "云南省食品检验研究院",
        "YNSP-2026-0416-08",
        "2026-04-16",
        "2026-10-15",
        "按 GB 2762、GB 2763 完成重金属与农残全项检测，检验结论为合格。",
        "双江春山茶叶专业合作社",
        "supply",
        IMG["factory"],
    ),
]

MILK_CERTS = [
    _cert(
        "cert-milk-permit",
        "生鲜乳收购许可证",
        "呼伦贝尔市农牧局",
        "NMYZ-2025-0311",
        "2025-03-01",
        "2028-02-28",
        "许可范围：生鲜乳收购与冷链暂存，覆盖雪山牧场全部挤奶单元。",
        "呼伦贝尔雪山牧场",
        "origin",
        IMG["dairy_farm"],
    ),
    _cert(
        "cert-milk-sc",
        "食品生产许可证",
        "内蒙古自治区市场监督管理局",
        "SC10515010000231",
        "2024-05-10",
        "2029-05-09",
        "许可类别：乳制品（巴氏杀菌乳），含灌装与包装工序。",
        "雪山乳业有限公司",
        "manufacture",
        IMG["factory"],
    ),
    _cert(
        "cert-milk-cold",
        "冷链温控抽检报告",
        "北京市食品检验研究院",
        "CCJC-2026-1101-02",
        "2026-11-01",
        "2026-11-21",
        "抽检 12 个温度采集点，全程处于 2–4℃ 区间，符合冷链运输要求。",
        "雪山乳业华北冷链分拨中心",
        "distribution",
        IMG["cold_chain"],
    ),
]

RICE_CERTS = [
    _cert(
        "cert-rice-green",
        "绿色食品认证证书",
        "中国绿色食品发展中心",
        "LB-03-2509011234A",
        "2025-09-01",
        "2028-08-31",
        "认证产品：稻花香 2 号大米，产地环境与生产过程符合绿色食品标准。",
        "五常市民乐水稻种植合作社",
        "origin",
        IMG["rice_paddy"],
    ),
    _cert(
        "cert-rice-sc",
        "食品生产许可证",
        "哈尔滨市市场监督管理局",
        "SC10123018400217",
        "2024-11-20",
        "2029-11-19",
        "许可类别：粮食加工品（大米），覆盖清理、砻谷、碾米与包装工序。",
        "五常稻源米业有限公司",
        "manufacture",
        IMG["factory"],
    ),
    _cert(
        "cert-rice-report",
        "出厂检验报告",
        "黑龙江省粮油质量检测站",
        "HLJLY-2026-1010-16",
        "2026-10-10",
        "2027-10-09",
        "完成水分、杂质、黄粒米与农残检测，检验结论为合格。",
        "五常稻源米业有限公司",
        "manufacture",
        IMG["factory"],
    ),
]

EXTRA_CERTS = [
    _cert(
        "cert-retail-license",
        "食品经营许可证",
        "杭州市市场监督管理局",
        "JY13301020188215",
        "2025-11-16",
        "2026-11-15",
        "经营项目：预包装食品销售（含冷藏冷冻食品），覆盖线下门店与线上销售。",
        "山野纪体验店 · 杭州湖滨 in77",
        "retail",
        IMG["retail"],
    ),
    _cert(
        "cert-organic-convert",
        "有机转换认证证书",
        "中绿华夏有机产品认证中心",
        "100OP2300788",
        "2024-11-01",
        "2026-10-31",
        "认证范围：茶叶种植（转换期），有效期届满，需完成再认证后方可继续使用标识。",
        "双江春山茶叶专业合作社",
        "origin",
        IMG["tea_garden"],
    ),
    _cert(
        "cert-coldchain-check",
        "冷链温控抽检报告",
        "北京市食品检验研究院",
        "CCJC-2026-1101-05",
        "2026-11-01",
        "2026-11-21",
        "抽检冷藏车与分拨冷库温度，全部处于 2–4℃ 区间，结论为合格。",
        "雪山乳业华北冷链分拨中心",
        "distribution",
        IMG["cold_chain"],
    ),
]


def _metric(label: str, value: str, unit: str | None = None, tone: str | None = None) -> dict:
    return {"label": label, "value": value, "unit": unit, "tone": tone}


def _node(
    node_id: str,
    stage: str,
    title: str,
    org: str,
    time: str,
    location: str,
    address: str,
    operator: str,
    description: str,
    metrics: list[dict],
    image: str,
    *,
    batch_no: str | None = None,
    cert_ids: list[str] | None = None,
) -> dict:
    return {
        "id": node_id,
        "stage": stage,
        "title": title,
        "org": org,
        "time": time,
        "location": location,
        "address": address,
        "operator": operator,
        "description": description,
        "metrics": metrics,
        "images": [image],
        "batch_no": batch_no,
        "cert_ids": cert_ids or [],
        "status": "done",
    }


TEA_NODES = [
    _node(
        "tea-origin",
        "origin",
        "古树春茶采摘",
        "双江勐库古茶山 3 号茶园",
        "2026-04-05 07:30",
        "云南省临沧市双江县勐库镇冰岛村",
        "勐库镇冰岛村 3 号古茶园（海拔 1,860m）",
        "茶园管理员 李扎妥",
        "清晨露水初散后开始采摘，仅取一芽二叶，全程手工。采摘批次与地块编号由手持终端写入溯源系统，并同步采集地块坐标与当日气象数据。",
        [
            _metric("海拔", "1,860", "m"),
            _metric("树龄", "320", "年"),
            _metric("采摘标准", "一芽二叶"),
            _metric("鲜叶重量", "86.4", "kg", "brand"),
        ],
        IMG["tea_garden"],
        batch_no="YC20260405-03",
    ),
    _node(
        "tea-supply",
        "supply",
        "鲜叶摊晾与初制",
        "双江春山茶叶专业合作社",
        "2026-04-05 16:20",
        "云南省临沧市双江县勐库镇",
        "勐库镇茶叶初制园区 6 号厂房",
        "初制师 俸国华",
        "鲜叶入厂后 4 小时内完成摊晾，萎凋后进行杀青、揉捻与发酵。每道工序记录温度与时长，初制完成后抽样送第三方快检。",
        [
            _metric("摊晾时长", "4.0", "h"),
            _metric("杀青温度", "78", "℃"),
            _metric("鲜叶含水率", "68", "%"),
            _metric("快检结果", "合格", None, "brand"),
        ],
        IMG["factory"],
        batch_no="CZ20260405-11",
        cert_ids=["cert-tea-report"],
    ),
    _node(
        "tea-manufacture",
        "manufacture",
        "精制拼配与罐装",
        "临沧山野纪茶业有限公司",
        "2026-04-12 09:10",
        "云南省临沧市临翔区工业园区",
        "临翔区生物产业园区 3 栋",
        "生产主管 张应红",
        "按批次完成筛分、风选、拼配与恒温烘焙，随后在十万级洁净车间完成罐装。出厂前按 GB 2762、GB 2763 完成全项检测。",
        [
            _metric("烘焙温度", "105", "℃"),
            _metric("洁净等级", "十万级"),
            _metric("抽检项目", "26", "项"),
            _metric("出厂结论", "合格", None, "brand"),
        ],
        IMG["factory"],
        batch_no="B20260412-YN03",
        cert_ids=["cert-tea-sc"],
    ),
    _node(
        "tea-distribution",
        "distribution",
        "成品入仓与区域分拨",
        "昆明云岭商贸有限公司",
        "2026-04-15 14:05",
        "云南省昆明市五华区物流园",
        "五华区物流园 8 号库",
        "仓储主管 杨晓东",
        "成品经检验合格后入区域中心仓，按订单分拨至华东各门店，运输全程温湿度在线记录。",
        [
            _metric("仓储温度", "22", "℃"),
            _metric("分拨时效", "18", "h"),
            _metric("发货数量", "1,200", "罐"),
            _metric("破损率", "0.2", "%"),
        ],
        IMG["warehouse"],
        batch_no="B20260412-YN03",
    ),
    _node(
        "tea-retail",
        "retail",
        "门店验收与上架",
        "山野纪体验店 · 杭州湖滨 in77",
        "2026-04-20 10:20",
        "浙江省杭州市上城区湖滨路 28 号",
        "湖滨 in77 B1 层 A12 铺位",
        "店长 周敏",
        "门店验收核对批次与溯源码后上架，消费者可通过包装二维码查询全链路信息。",
        [
            _metric("上架数量", "240", "罐"),
            _metric("门店温度", "23", "℃"),
            _metric("验收结论", "合格", None, "brand"),
            _metric("动销周期", "12", "天"),
        ],
        IMG["retail"],
        batch_no="B20260412-YN03",
    ),
    _node(
        "tea-user",
        "user",
        "消费者签收与查询",
        "消费者 · 杭州市西湖区",
        "2026-05-02 19:12",
        "浙江省杭州市西湖区",
        "线上订单签收地址（已脱敏）",
        None,
        "消费者签收后扫码查询，系统记录首次查询时间与查询地区，用于防伪与异常监测。",
        [
            _metric("查询次数", "3", "次"),
            _metric("首次查询", "2026-05-02"),
            _metric("签收时效", "2", "天"),
            _metric("验真结果", "正品", None, "brand"),
        ],
        IMG["doorstep"],
    ),
]

MILK_NODES = [
    _node(
        "milk-origin",
        "origin",
        "牧场挤奶与奶源检测",
        "呼伦贝尔雪山牧场",
        "2026-06-01 05:20",
        "内蒙古自治区呼伦贝尔市额尔古纳市",
        "黑山头镇雪山牧场 2 号挤奶厅",
        "牧场主管 巴特尔",
        "牧场清晨首轮挤奶，采集奶源样本完成抗生素与体细胞检测，检测合格后进入 2–4℃ 冷链暂存。",
        [
            _metric("存栏奶牛", "1,860", "头"),
            _metric("奶源温度", "3.8", "℃"),
            _metric("体细胞检测", "合格", None, "brand"),
            _metric("日产量", "28.6", "t"),
        ],
        IMG["dairy_farm"],
        batch_no="NZ20260601-02",
    ),
    _node(
        "milk-supply",
        "supply",
        "冷链集运至加工厂",
        "呼伦贝尔绿源奶业合作社",
        "2026-06-01 09:40",
        "内蒙古自治区呼伦贝尔市额尔古纳市",
        "额尔古纳市工业园区奶源集运站",
        "运输主管 乌兰",
        "奶源经冷链集运车运抵加工厂，全程温度在线监测，到厂后完成交接检验。",
        [
            _metric("运输温度", "3.2", "℃"),
            _metric("到场时长", "2.5", "h"),
            _metric("交接检验", "合格", None, "brand"),
            _metric("奶罐编号", "NM-0712"),
        ],
        IMG["cold_chain"],
        batch_no="NY20260601-07",
        cert_ids=["cert-milk-permit"],
    ),
    _node(
        "milk-manufacture",
        "manufacture",
        "巴氏杀菌与灌装",
        "雪山乳业有限公司",
        "2026-06-01 14:30",
        "内蒙古自治区呼和浩特市和林格尔县",
        "和林格尔乳业开发区 2 号厂房",
        "生产主管 赵磊",
        "采用巴氏杀菌工艺处理，随后完成灌装与封盖，批次信息同步写入溯源系统。",
        [
            _metric("杀菌温度", "85", "℃"),
            _metric("灌装数量", "6,400", "瓶"),
            _metric("菌落总数", "合格", None, "brand"),
            _metric("批次检测", "12", "项"),
        ],
        IMG["factory"],
        batch_no="B20260601-NM12",
        cert_ids=["cert-milk-sc"],
    ),
    _node(
        "milk-distribution",
        "distribution",
        "华北冷链分拨",
        "雪山乳业华北冷链分拨中心",
        "2026-06-02 03:10",
        "北京市朝阳区冷链物流园",
        "朝阳区冷链物流园 3 号库",
        "冷链主管 刘芳",
        "成品进入华北冷链分拨中心，按门店订单分拣装车，运输温度保持在 2–4℃。",
        [
            _metric("冷库温度", "2.8", "℃"),
            _metric("分拨时效", "6", "h"),
            _metric("发运门店", "42", "家"),
            _metric("温控异常", "0", "次"),
        ],
        IMG["cold_chain"],
        batch_no="B20260601-NM12",
        cert_ids=["cert-milk-cold"],
    ),
    _node(
        "milk-retail",
        "retail",
        "门店冷藏上架",
        "永辉超市 · 杭州西湖店",
        "2026-06-02 09:00",
        "浙江省杭州市西湖区文三路 288 号",
        "文三路 288 号 B1 层冷藏区",
        "生鲜主管 吴倩",
        "门店完成到店验收后进入冷藏柜销售，价签与溯源码一一对应。",
        [
            _metric("到店温度", "3.5", "℃"),
            _metric("上架数量", "320", "瓶"),
            _metric("验收结论", "合格", None, "brand"),
            _metric("保质期剩余", "12", "天"),
        ],
        IMG["retail"],
        batch_no="B20260601-NM12",
    ),
    _node(
        "milk-user",
        "user",
        "消费者签收与查询",
        "消费者 · 杭州市拱墅区",
        "2026-06-03 08:15",
        "浙江省杭州市拱墅区",
        "线上订单签收地址（已脱敏）",
        None,
        "消费者购买后扫码查询，可查看奶源、生产与冷链温控记录。",
        [
            _metric("查询次数", "1", "次"),
            _metric("首次查询", "2026-06-03"),
            _metric("签收时效", "1", "天"),
            _metric("验真结果", "正品", None, "brand"),
        ],
        IMG["doorstep"],
    ),
]

RICE_NODES = [
    _node(
        "rice-origin",
        "origin",
        "当季水稻收割",
        "五常市民乐水稻种植合作社",
        "2026-10-08 06:40",
        "黑龙江省哈尔滨市五常市民乐朝鲜族乡",
        "民乐乡 HL-05 号地块",
        "合作社理事 金明洙",
        "水稻成熟后按地块分区收割，联合收割机同步记录地块编号与收割时间。",
        [
            _metric("地块编号", "HL-05"),
            _metric("收割面积", "320", "亩"),
            _metric("收割含水率", "24", "%"),
            _metric("收割时间", "06:40"),
        ],
        IMG["rice_paddy"],
        batch_no="SG20261008-05",
    ),
    _node(
        "rice-supply",
        "supply",
        "烘干与临时仓储",
        "五常金穗粮食收储有限公司",
        "2026-10-09 15:20",
        "黑龙江省哈尔滨市五常市粮食产业园",
        "粮食产业园 2 号仓库",
        "仓储主管 孙立",
        "稻谷进入烘干中心处理至安全水分，随后转入临时仓储并完成抽样检验。",
        [
            _metric("烘干温度", "42", "℃"),
            _metric("入库水分", "14.5", "%"),
            _metric("仓储温度", "18", "℃"),
            _metric("抽检结论", "合格", None, "brand"),
        ],
        IMG["warehouse"],
        batch_no="SG20261008-05",
        cert_ids=["cert-rice-green"],
    ),
    _node(
        "rice-manufacture",
        "manufacture",
        "碾米加工与包装",
        "五常稻源米业有限公司",
        "2026-10-12 10:00",
        "黑龙江省哈尔滨市五常市经济开发区",
        "经济开发区 5 号碾米车间",
        "生产厂长 王海",
        "稻谷经清理、砻谷、碾米、色选与抛光后包装，出厂前完成质量与农残检测。",
        [
            _metric("出米率", "68", "%"),
            _metric("色选精度", "99.9", "%"),
            _metric("包装数量", "3,200", "袋"),
            _metric("出厂检验", "合格", None, "brand"),
        ],
        IMG["factory"],
        batch_no="B20261008-HL05",
        cert_ids=["cert-rice-sc", "cert-rice-report"],
    ),
    _node(
        "rice-distribution",
        "distribution",
        "区域仓配",
        "杭州浙粮供应链有限公司",
        "2026-10-18 09:30",
        "浙江省杭州市余杭区",
        "余杭区粮食物流中心 1 号库",
        "仓配经理 陈静",
        "成品米按区域订单发运至华东仓配中心，仓储环境保持干燥通风。",
        [
            _metric("仓储湿度", "55", "%"),
            _metric("分拨时效", "36", "h"),
            _metric("发运数量", "2,600", "袋"),
            _metric("破损率", "0.1", "%"),
        ],
        IMG["warehouse"],
        batch_no="B20261008-HL05",
    ),
    _node(
        "rice-retail",
        "retail",
        "商超上架销售",
        "盒马鲜生 · 上海静安店",
        "2026-10-22 11:15",
        "上海市静安区南京西路 1688 号",
        "南京西路 1688 号 B1 层粮油区",
        "粮油主管 范琳",
        "商超验收后上架销售，消费者可通过包装溯源码查询产地与加工信息。",
        [
            _metric("上架数量", "420", "袋"),
            _metric("门店温度", "22", "℃"),
            _metric("验收结论", "合格", None, "brand"),
            _metric("动销周期", "9", "天"),
        ],
        IMG["retail"],
        batch_no="B20261008-HL05",
    ),
    _node(
        "rice-user",
        "user",
        "消费者签收与查询",
        "消费者 · 上海市浦东新区",
        "2026-10-26 18:30",
        "上海市浦东新区",
        "线上订单签收地址（已脱敏）",
        None,
        "消费者签收后扫码查询，可查看种植、收储、加工与流通全过程。",
        [
            _metric("查询次数", "2", "次"),
            _metric("首次查询", "2026-10-26"),
            _metric("签收时效", "2", "天"),
            _metric("验真结果", "正品", None, "brand"),
        ],
        IMG["doorstep"],
    ),
]

PRODUCT_DEFS = [
    {
        "product": {
            "id": "p-tea",
            "trace_code": "LK2026CN05001234",
            "name": "高山云雾古树红茶",
            "brand": "山野纪",
            "spec": "100g / 罐",
            "category": "茶叶",
            "thumb": IMG["tea_product"],
            "batch_no": "B20260412-YN03",
            "production_date": "2026-04-18",
            "expiry_date": "2028-04-17",
            "shelf_life": "36 个月",
            "origin": "云南省临沧市双江县勐库镇",
            "price": "¥268",
            "summary": [
                _metric("原料产地", "云南 · 勐库"),
                _metric("工艺", "古树全发酵"),
                _metric("质检结论", "合格", None, "brand"),
                _metric("链路节点", "6 个"),
            ],
            "block_chain": "长安链 · 溯源存证",
            "block_tx_hash": "0x7f3a9c41d8b2e6f05a1c73bd94e8a2f61c0d5b7e",
            "block_height": "28,461,902",
            "block_time": "2026-05-02 19:12:41",
            "duration_days": 27,
            "distance_km": 2860,
            "sort_order": 1,
        },
        "entity_ids": [
            "e-tea-origin",
            "e-tea-supply",
            "e-tea-mfg",
            "e-tea-dist",
            "e-tea-retail",
        ],
        "nodes": TEA_NODES,
        "certs": TEA_CERTS,
    },
    {
        "product": {
            "id": "p-milk",
            "trace_code": "LK2026D01004567",
            "name": "雪山牧场 低温鲜牛乳",
            "brand": "雪山牧场",
            "spec": "950mL / 瓶",
            "category": "乳制品",
            "thumb": IMG["milk_product"],
            "batch_no": "B20260601-NM12",
            "production_date": "2026-06-01",
            "expiry_date": "2026-06-16",
            "shelf_life": "15 天",
            "origin": "内蒙古呼伦贝尔额尔古纳市",
            "price": "¥32.8",
            "summary": [
                _metric("奶源基地", "呼伦贝尔"),
                _metric("工艺", "巴氏杀菌"),
                _metric("质检结论", "合格", None, "brand"),
                _metric("链路节点", "6 个"),
            ],
            "block_chain": "长安链 · 溯源存证",
            "block_tx_hash": "0x2b8e5d9147cae03f6d28ab5c71e94d0f83a6c25b",
            "block_height": "28,902,471",
            "block_time": "2026-06-03 08:15:09",
            "duration_days": 2,
            "distance_km": 2180,
            "sort_order": 2,
        },
        "entity_ids": [
            "e-milk-origin",
            "e-milk-supply",
            "e-milk-mfg",
            "e-milk-dist",
            "e-milk-retail",
        ],
        "nodes": MILK_NODES,
        "certs": MILK_CERTS,
    },
    {
        "product": {
            "id": "p-rice",
            "trace_code": "LK2026R08007890",
            "name": "五常稻花香 2 号 当季新米",
            "brand": "稻源",
            "spec": "5kg / 袋",
            "category": "粮油",
            "thumb": IMG["rice_product"],
            "batch_no": "B20261008-HL05",
            "production_date": "2026-10-08",
            "expiry_date": "2027-10-07",
            "shelf_life": "12 个月",
            "origin": "黑龙江省哈尔滨市五常市民乐朝鲜族乡",
            "price": "¥98",
            "summary": [
                _metric("产地", "五常 · 民乐"),
                _metric("品种", "稻花香 2 号"),
                _metric("质检结论", "合格", None, "brand"),
                _metric("链路节点", "6 个"),
            ],
            "block_chain": "长安链 · 溯源存证",
            "block_tx_hash": "0x94c17e2f5ab8d0346e70cb91f2d84a6c05b3e719",
            "block_height": "29,118,640",
            "block_time": "2026-10-26 18:30:52",
            "duration_days": 28,
            "distance_km": 2340,
            "sort_order": 3,
        },
        "entity_ids": [
            "e-rice-origin",
            "e-rice-supply",
            "e-rice-mfg",
            "e-rice-dist",
            "e-rice-retail",
        ],
        "nodes": RICE_NODES,
        "certs": RICE_CERTS,
    },
]

BATCH_DEFS = [
    {
        "id": "b-01",
        "batch_no": "B20261008-HL05",
        "product_code": "LK2026R08007890",
        "product_name": "五常稻花香 2 号 当季新米",
        "brand": "稻源",
        "category": "粮油",
        "specification": "5kg / 袋",
        "thumb": IMG["rice_product"],
        "production_date": "2026-10-08",
        "expiry_date": "2027-10-07",
        "quantity": 3200,
        "unit": "袋",
        "progress": 6,
        "current_node": "user",
        "status": "done",
        "updated_at": "2026-10-26 18:30",
    },
    {
        "id": "b-02",
        "batch_no": "B20260412-YN03",
        "product_code": "LK2026CN05001234",
        "product_name": "高山云雾古树红茶",
        "brand": "山野纪",
        "category": "茶叶",
        "specification": "100g / 罐",
        "thumb": IMG["tea_product"],
        "production_date": "2026-04-18",
        "expiry_date": "2028-04-17",
        "quantity": 1200,
        "unit": "罐",
        "progress": 6,
        "current_node": "user",
        "status": "done",
        "updated_at": "2026-05-02 19:12",
    },
    {
        "id": "b-03",
        "batch_no": "B20260601-NM12",
        "product_code": "LK2026D01004567",
        "product_name": "雪山牧场 低温鲜牛乳",
        "brand": "雪山牧场",
        "category": "乳制品",
        "specification": "950mL / 瓶",
        "thumb": IMG["milk_product"],
        "production_date": "2026-06-01",
        "expiry_date": "2026-06-16",
        "quantity": 6400,
        "unit": "瓶",
        "progress": 6,
        "current_node": "user",
        "status": "done",
        "updated_at": "2026-06-03 08:15",
    },
    {
        "id": "b-04",
        "batch_no": "B20261026-HL06",
        "product_code": "LK2026R08007890",
        "product_name": "五常稻花香 2 号 当季新米",
        "brand": "稻源",
        "category": "粮油",
        "specification": "5kg / 袋",
        "thumb": IMG["rice_product"],
        "production_date": "2026-10-26",
        "expiry_date": "2027-10-25",
        "quantity": 2600,
        "unit": "袋",
        "progress": 4,
        "current_node": "retail",
        "status": "active",
        "updated_at": "2026-11-01 16:42",
    },
    {
        "id": "b-05",
        "batch_no": "B20261030-YN04",
        "product_code": "LK2026CN05001234",
        "product_name": "高山云雾古树红茶 · 秋茶",
        "brand": "山野纪",
        "category": "茶叶",
        "specification": "100g / 罐",
        "thumb": IMG["tea_product"],
        "production_date": "2026-10-30",
        "expiry_date": "2029-10-29",
        "quantity": 900,
        "unit": "罐",
        "progress": 3,
        "current_node": "manufacture",
        "status": "active",
        "updated_at": "2026-11-02 09:18",
    },
    {
        "id": "b-06",
        "batch_no": "B20261101-NM13",
        "product_code": "LK2026D01004567",
        "product_name": "雪山牧场 低温鲜牛乳",
        "brand": "雪山牧场",
        "category": "乳制品",
        "specification": "950mL / 瓶",
        "thumb": IMG["milk_product"],
        "production_date": "2026-11-01",
        "expiry_date": "2026-11-16",
        "quantity": 5200,
        "unit": "瓶",
        "progress": 2,
        "current_node": "supply",
        "status": "active",
        "updated_at": "2026-11-02 06:35",
    },
    {
        "id": "b-07",
        "batch_no": "B20261028-YN02",
        "product_code": "LK2026CN05001234",
        "product_name": "高山云雾古树红茶",
        "brand": "山野纪",
        "category": "茶叶",
        "specification": "100g / 罐",
        "thumb": IMG["tea_product"],
        "production_date": "2026-10-28",
        "expiry_date": "2029-10-27",
        "quantity": 680,
        "unit": "罐",
        "progress": 2,
        "current_node": "supply",
        "status": "risk",
        "updated_at": "2026-10-31 21:05",
    },
    {
        "id": "b-08",
        "batch_no": "B20261020-HL04",
        "product_code": "LK2026R08007890",
        "product_name": "五常稻花香 2 号 当季新米",
        "brand": "稻源",
        "category": "粮油",
        "specification": "5kg / 袋",
        "thumb": IMG["rice_product"],
        "production_date": "2026-10-20",
        "expiry_date": "2027-10-19",
        "quantity": 1800,
        "unit": "袋",
        "progress": 5,
        "current_node": "user",
        "status": "active",
        "updated_at": "2026-11-01 11:26",
    },
    {
        "id": "b-09",
        "batch_no": "B20261102-NM14",
        "product_code": "LK2026D01004567",
        "product_name": "雪山牧场 低温鲜牛乳",
        "brand": "雪山牧场",
        "category": "乳制品",
        "specification": "950mL / 瓶",
        "thumb": IMG["milk_product"],
        "production_date": "2026-11-02",
        "expiry_date": "2026-11-17",
        "quantity": 4800,
        "unit": "瓶",
        "progress": 0,
        "current_node": "origin",
        "status": "pending",
        "updated_at": "2026-11-02 05:10",
    },
]

# (code, 商品索引, 状态, 扫码次数, 首次扫码, 生成时间)
CODE_SEED = [
    ("LK2026CN05001234", 0, "scanned", 3, "2026-05-02 19:12", "2026-04-18 10:20"),
    ("LK2026D01004567", 1, "scanned", 1, "2026-06-03 08:15", "2026-06-01 15:02"),
    ("LK2026R08007890", 2, "scanned", 2, "2026-10-26 18:30", "2026-10-09 09:44"),
    ("LK2026CN05001235", 0, "active", 0, "", "2026-10-29 09:12"),
    ("LK2026CN05001236", 0, "active", 0, "", "2026-10-29 09:12"),
    ("LK2026CN05001237", 0, "idle", 0, "", "2026-10-30 14:26"),
    ("LK2026CN05001238", 0, "idle", 0, "", "2026-10-30 14:26"),
    ("LK2026D01004568", 1, "scanned", 1, "2026-11-01 20:14", "2026-10-31 16:40"),
    ("LK2026D01004569", 1, "active", 0, "", "2026-10-31 16:40"),
    ("LK2026D01004570", 1, "idle", 0, "", "2026-11-01 08:05"),
    ("LK2026D01004571", 1, "risk", 18, "2026-10-31 03:22", "2026-10-30 10:12"),
    ("LK2026R08007891", 2, "scanned", 4, "2026-10-28 09:04", "2026-10-20 11:30"),
    ("LK2026R08007892", 2, "scanned", 2, "2026-10-30 12:45", "2026-10-20 11:30"),
    ("LK2026R08007893", 2, "active", 0, "", "2026-10-20 11:30"),
    ("LK2026R08007894", 2, "idle", 0, "", "2026-10-21 09:18"),
    ("LK2026CN05001239", 0, "idle", 0, "", "2026-11-01 10:00"),
    ("LK2026CN05001240", 0, "active", 0, "", "2026-11-01 10:00"),
    ("LK2026D01004572", 1, "active", 0, "", "2026-11-01 17:22"),
    ("LK2026R08007895", 2, "active", 0, "", "2026-11-02 08:12"),
    ("LK2026R08007896", 2, "idle", 0, "", "2026-11-02 08:12"),
    ("LK2026CN05001241", 0, "risk", 27, "2026-10-29 02:10", "2026-10-25 13:00"),
    ("LK2026D01004573", 1, "scanned", 1, "2026-11-02 07:34", "2026-11-01 19:40"),
    ("LK2026R08007897", 2, "scanned", 1, "2026-11-02 10:02", "2026-11-01 15:30"),
    ("LK2026CN05001242", 0, "scanned", 2, "2026-11-01 21:48", "2026-10-31 10:15"),
]

ALERT_DEFS = [
    {
        "id": "al-01",
        "title": "同一溯源码异地高频扫码",
        "desc": "LK2026CN05001241 在 2 小时内被 4 个省份扫码 27 次，疑似包装复制。",
        "level": "high",
        "time": "2026-11-02 10:24",
        "handled": False,
    },
    {
        "id": "al-02",
        "title": "未激活溯源码被查询",
        "desc": "批次 B20261028-YN02 有 6 枚未激活码被扫码查询，请核查赋码环节。",
        "level": "medium",
        "time": "2026-11-02 08:16",
        "handled": False,
    },
    {
        "id": "al-03",
        "title": "凭证即将到期",
        "desc": "3 张凭证将在 30 天内到期，其中 1 张为门店食品经营许可证。",
        "level": "medium",
        "time": "2026-11-01 18:00",
        "handled": False,
    },
    {
        "id": "al-04",
        "title": "冷链温度短时超限",
        "desc": "B20261101-NM13 运输途中出现 6.2℃ 记录 2 次，已自动生成复核任务。",
        "level": "low",
        "time": "2026-11-01 14:32",
        "handled": True,
    },
]

ANOMALY_DEFS = [
    {
        "id": "an-01",
        "code": "LK2026CN05001241",
        "product_name": "高山云雾古树红茶",
        "region": "广东 · 深圳",
        "scans": 27,
        "type": "异地高频扫码",
        "level": "high",
        "time": "2026-11-02 10:24",
        "handled": False,
    },
    {
        "id": "an-02",
        "code": "LK2026D01004571",
        "product_name": "雪山牧场 低温鲜牛乳",
        "region": "江苏 · 苏州",
        "scans": 18,
        "type": "短时重复扫码",
        "level": "medium",
        "time": "2026-11-01 21:08",
        "handled": False,
    },
    {
        "id": "an-03",
        "code": "LK2026R08007896",
        "product_name": "五常稻花香 2 号 当季新米",
        "region": "浙江 · 杭州",
        "scans": 9,
        "type": "未激活码查询",
        "level": "medium",
        "time": "2026-11-01 16:45",
        "handled": False,
    },
    {
        "id": "an-04",
        "code": "LK2026CN05001238",
        "product_name": "高山云雾古树红茶",
        "region": "北京 · 朝阳",
        "scans": 6,
        "type": "跨区域扫码",
        "level": "low",
        "time": "2026-10-31 11:22",
        "handled": True,
    },
    {
        "id": "an-05",
        "code": "LK2026R08007892",
        "product_name": "五常稻花香 2 号 当季新米",
        "region": "上海 · 浦东",
        "scans": 5,
        "type": "扫码设备异常",
        "level": "low",
        "time": "2026-10-30 19:36",
        "handled": True,
    },
]

QUERY_TREND = [
    18240, 19680, 20120, 18960, 21480, 23620, 22840, 20640, 22180, 24860,
    26120, 23940, 25480, 27860, 26420, 24860, 27240, 29680, 28420, 30120,
    28960, 31240, 29880, 32460, 31840, 33420, 32680, 34260, 35120, 33420,
]

SCAN_TREND = [
    11840, 12460, 13020, 12180, 13960, 15240, 14860, 13520, 14280, 15860,
    16620, 15480, 16240, 17680, 16920, 15940, 17260, 18480, 17840, 18960,
    18320, 19640, 18880, 20260, 19840, 20860, 20420, 21480, 21960, 20840,
]

REGION_SEED = [
    ("浙江省", 86420),
    ("广东省", 72180),
    ("江苏省", 64300),
    ("上海市", 58940),
    ("北京市", 52760),
    ("四川省", 41280),
    ("山东省", 38460),
    ("福建省", 32180),
]

CHANNEL_SEED = [
    ("微信扫一扫", 6200),
    ("支付宝扫码", 2300),
    ("手动输入", 900),
    ("小程序内查询", 600),
]

HOURLY_SEED = [
    820, 460, 320, 280, 360, 980, 2840, 4680, 6820, 7240, 6980, 6420,
    5860, 6120, 6480, 6940, 7280, 7620, 8240, 7860, 6420, 4380, 2640, 1480,
]


async def seed_if_empty(session: AsyncSession) -> bool:
    """写入示例数据；已有商品数据时直接跳过。"""
    existing = await session.scalar(select(func.count(TraceProduct.id)))
    if existing:
        return False

    entities: dict[str, Entity] = {}
    for item in ENTITY_DEFS:
        data = dict(item)
        data["joined_at"] = _d(data["joined_at"])
        entity = Entity(**data)
        entities[entity.id] = entity
        session.add(entity)
    await session.flush()

    products: dict[str, TraceProduct] = {}
    for definition in PRODUCT_DEFS:
        product_data = dict(definition["product"])
        product_data["production_date"] = _d(product_data["production_date"])
        product_data["expiry_date"] = _d(product_data["expiry_date"])
        product_data["block_time"] = datetime.fromisoformat(product_data["block_time"])
        product = TraceProduct(**product_data)
        product.entities = [entities[entity_id] for entity_id in definition["entity_ids"]]
        for node_data in definition["nodes"]:
            node_payload = dict(node_data)
            node_payload["time"] = _dt(node_payload["time"])
            product.nodes.append(TraceNode(**node_payload))
        session.add(product)
        await session.flush()

        for cert_data in definition["certs"]:
            cert_payload = dict(cert_data)
            cert_payload["issued_at"] = _d(cert_payload["issued_at"])
            cert_payload["expires_at"] = _d(cert_payload["expires_at"])
            session.add(TraceCertificate(product_id=product.id, **cert_payload))
        products[product.trace_code] = product

    for cert_data in EXTRA_CERTS:
        cert_payload = dict(cert_data)
        cert_payload["issued_at"] = _d(cert_payload["issued_at"])
        cert_payload["expires_at"] = _d(cert_payload["expires_at"])
        session.add(TraceCertificate(**cert_payload))

    for item in BATCH_DEFS:
        batch_data = dict(item)
        product = products.get(batch_data["product_code"])
        batch_data["product_id"] = product.id if product else None
        batch_data["production_date"] = _d(batch_data["production_date"])
        batch_data["expiry_date"] = _d(batch_data["expiry_date"])
        batch_data["updated_at"] = _dt(batch_data["updated_at"])
        session.add(Batch(**batch_data))

    ordered_products = list(products.values())
    for code, product_index, status, scans, first_scan, created_at in CODE_SEED:
        product = ordered_products[product_index]
        session.add(
            TraceCode(
                code=code,
                product_id=product.id,
                product_code=product.trace_code,
                product_name=product.name,
                batch_no=product.batch_no,
                status=status,
                scans=scans,
                first_scan_at=_dt(first_scan) if first_scan else None,
                activated_at=_dt(created_at) if status != "idle" else None,
                created_at=_dt(created_at),
            )
        )

    for item in ALERT_DEFS:
        data = dict(item)
        data["time"] = _dt(data["time"])
        if data["handled"]:
            data["handled_at"] = now_local()
        session.add(Alert(**data))

    for item in ANOMALY_DEFS:
        data = dict(item)
        data["time"] = _dt(data["time"])
        if data["handled"]:
            data["handled_at"] = now_local()
        session.add(Anomaly(**data))

    end = today_local()
    for index, (query_count, scan_count) in enumerate(zip(QUERY_TREND, SCAN_TREND)):
        session.add(
            DailyStat(
                stat_date=end - timedelta(days=len(QUERY_TREND) - 1 - index),
                query_count=query_count,
                scan_count=scan_count,
            )
        )

    for region, scans in REGION_SEED:
        session.add(RegionStat(region=region, scans=scans))

    for channel, scans in CHANNEL_SEED:
        session.add(ChannelStat(channel=channel, scans=scans))

    for hour, scans in enumerate(HOURLY_SEED):
        session.add(HourlyStat(hour=hour, scans=scans))

    session.add(
        PlatformSetting(
            id=1,
            name="链控 · 全链路溯源平台",
            company="链控数字科技有限公司",
            hotline="400-800-1288",
            email="trace@liankong.cn",
            retention_days="10",
            timezone="Asia/Shanghai",
            chain_name="长安链 · 溯源存证",
            consensus_nodes="12 / 12 在线",
            block_height="29,118,640",
            daily_proofs="18,420",
            avg_confirm_seconds="1.8",
            notifications={"risk": True, "expire": True, "weekly": False, "audit": True},
        )
    )

    await session.commit()
    logger.info("示例数据初始化完成：%s 个商品，%s 个主体", len(products), len(entities))
    return True

