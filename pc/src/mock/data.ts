import type {
  ActivityItem,
  AlertItem,
  AnomalyItem,
  Batch,
  CategoryShare,
  CertItem,
  CertStatus,
  CodeItem,
  Entity,
  RegionStat,
  TraceCert,
  TraceCompany,
  TraceNode,
  TraceProduct,
} from '@/types'

/** 统一图片生成入口，保持与移动端一致的视觉风格 */
const img = (prompt: string, size: 'square' | 'landscape_4_3' = 'landscape_4_3') =>
  `https://trae-api-cn.mchost.guru/api/ide/v1/tool_text_to_image?prompt=${encodeURIComponent(
    prompt
  )}&image_size=${size}`

const IMG = {
  teaProduct: img(
    'premium Chinese black tea loose leaves in a matte ceramic canister, minimal product photography, soft natural light, warm neutral gray background, top view',
    'square'
  ),
  milkProduct: img(
    'chilled fresh milk in a glass bottle with minimal white label, condensation droplets, soft studio light, clean light gray background',
    'square'
  ),
  riceProduct: img(
    'premium white rice in a linen sack with a wooden scoop, minimal food product photography, soft daylight, neutral gray background',
    'square'
  ),
  teaGarden: img(
    'terraced tea plantation on a misty mountain at sunrise, lush green hills, aerial view, cinematic soft light'
  ),
  dairyFarm: img(
    'modern dairy farm pasture with cows grazing at golden hour, clean green grassland, wide landscape, natural light'
  ),
  ricePaddy: img(
    'golden rice paddy field ready for harvest in northeast China, clear sky, wide landscape, warm afternoon light'
  ),
  factory: img(
    'modern clean food factory production line, stainless steel equipment, workers in white uniforms, bright sterile lighting'
  ),
  coldChain: img(
    'refrigerated logistics truck driving on a highway at dawn, clean minimal photography, cool tones'
  ),
  warehouse: img(
    'modern logistics warehouse interior with organized pallets and tall shelves, bright clean lighting, wide angle'
  ),
  retail: img(
    'upscale retail grocery store shelf display with warm lighting, clean minimal interior, shallow depth of field'
  ),
  doorstep: img(
    'cardboard parcel box on a doorstep with soft morning light, minimal composition, neutral background'
  ),
}

/* ============================ 产品一：茶叶 ============================ */

const teaNodes: TraceNode[] = [
  {
    id: 'tea-origin',
    stage: 'origin',
    title: '古树春茶采摘',
    org: '双江勐库古茶山 3 号茶园',
    time: '2026-04-05 07:30',
    location: '云南省临沧市双江县勐库镇冰岛村',
    address: '勐库镇冰岛村 3 号古茶园（海拔 1,860m）',
    operator: '茶园管理员 李扎妥',
    description:
      '清晨露水初散后开始采摘，仅取一芽二叶，全程手工。采摘批次与地块编号由手持终端写入溯源系统，并同步采集地块坐标与当日气象数据。',
    metrics: [
      { label: '海拔', value: '1,860', unit: 'm' },
      { label: '树龄', value: '320', unit: '年' },
      { label: '采摘标准', value: '一芽二叶' },
      { label: '鲜叶重量', value: '86.4', unit: 'kg', tone: 'brand' },
    ],
    images: [IMG.teaGarden],
    batchNo: 'YC20260405-03',
    status: 'done',
  },
  {
    id: 'tea-supply',
    stage: 'supply',
    title: '鲜叶摊晾与初制',
    org: '双江春山茶叶专业合作社',
    time: '2026-04-05 16:20',
    location: '云南省临沧市双江县勐库镇',
    address: '勐库镇茶叶初制园区 6 号厂房',
    operator: '初制师 俸国华',
    description:
      '鲜叶入厂后 4 小时内完成摊晾，萎凋后进行杀青、揉捻与发酵。每道工序记录温度与时长，初制完成后抽样送第三方快检。',
    metrics: [
      { label: '摊晾时长', value: '4.0', unit: 'h' },
      { label: '杀青温度', value: '78', unit: '℃' },
      { label: '鲜叶含水率', value: '68', unit: '%' },
      { label: '快检结果', value: '合格', tone: 'brand' },
    ],
    images: [IMG.factory],
    batchNo: 'CZ20260405-11',
    certIds: ['tea-cert-op'],
    status: 'done',
  },
  {
    id: 'tea-manufacture',
    stage: 'manufacture',
    title: '精制拼配与罐装',
    org: '临沧山野纪茶业有限公司',
    time: '2026-04-12 09:10',
    location: '云南省临沧市临翔区工业园区',
    address: '临翔区生物产业园区 3 栋',
    operator: '生产主管 张应红',
    description:
      '按批次完成筛分、风选、拼配与恒温烘焙，随后在十万级洁净车间完成罐装。出厂前按 GB 2762、GB 2763 完成全项检测。',
    metrics: [
      { label: '成品批次', value: 'B20260412-YN03' },
      { label: '成品数量', value: '1,200', unit: '罐' },
      { label: '含水率', value: '5.2', unit: '%' },
      { label: '出厂检验', value: '合格', tone: 'brand' },
    ],
    images: [IMG.factory],
    batchNo: 'B20260412-YN03',
    certIds: ['tea-cert-sc', 'tea-cert-test'],
    status: 'done',
  },
  {
    id: 'tea-distribution',
    stage: 'distribution',
    title: '区域仓储与分销',
    org: '昆明云岭商贸有限公司',
    time: '2026-04-18 14:40',
    location: '云南省昆明市经开区',
    address: '昆明经开区物流园 B7 库',
    operator: '仓储主管 王海',
    description:
      '成品经出厂检验后入区域仓，采用恒温仓储（18–24℃），按订单分拨至华东、华南门店。运输车辆与温湿度记录全程关联本批次。',
    metrics: [
      { label: '入库数量', value: '800', unit: '罐' },
      { label: '仓内温度', value: '22', unit: '℃' },
      { label: '仓内湿度', value: '52', unit: '%RH' },
      { label: '运输方式', value: '陆运' },
    ],
    images: [IMG.warehouse],
    batchNo: 'B20260412-YN03',
    status: 'done',
  },
  {
    id: 'tea-retail',
    stage: 'retail',
    title: '门店上架销售',
    org: '山野纪体验店 · 杭州湖滨 in77',
    time: '2026-04-26 10:05',
    location: '浙江省杭州市上城区湖滨商圈',
    address: '湖滨银泰 in77 C 区 1F-0821',
    operator: '店长 陈雨',
    description:
      '到店验收核对批次、数量与外观后上架，陈列于恒温茶柜。门店每笔销售与溯源码绑定，消费者可扫码核验。',
    metrics: [
      { label: '门店编号', value: 'SH-0821' },
      { label: '上架数量', value: '36', unit: '罐' },
      { label: '零售价', value: '268', unit: '元' },
      { label: '陈列条件', value: '恒温茶柜' },
    ],
    images: [IMG.retail],
    batchNo: 'B20260412-YN03',
    status: 'done',
  },
  {
    id: 'tea-user',
    stage: 'user',
    title: '消费者签收',
    org: '终端消费者',
    time: '2026-05-02 19:12',
    location: '浙江省杭州市西湖区',
    address: '线下门店自提',
    description:
      '消费者到店自提并完成首次扫码验真。本次查询为本溯源码第 3 次查询，均在合理范围内，未发现异常扫码风险。',
    metrics: [
      { label: '签收方式', value: '门店自提' },
      { label: '距生产', value: '14', unit: '天' },
      { label: '首次查询', value: '2026-05-02 19:12' },
      { label: '查询次数', value: '3', unit: '次', tone: 'brand' },
    ],
    images: [IMG.doorstep],
    status: 'done',
  },
]

const teaCerts: TraceCert[] = [
  {
    id: 'tea-cert-op',
    name: '有机产品认证证书',
    issuer: '中绿华夏有机产品认证中心',
    no: '100OP2300451',
    issuedAt: '2025-06-18',
    expiresAt: '2027-06-17',
    status: 'valid',
    summary: '认证范围：茶叶（红茶）种植与初加工，认证面积 260 亩。',
    image: IMG.teaGarden,
  },
  {
    id: 'tea-cert-sc',
    name: '食品生产许可证',
    issuer: '云南省市场监督管理局',
    no: 'SC11453092500123',
    issuedAt: '2024-09-01',
    expiresAt: '2029-08-31',
    status: 'valid',
    summary: '许可类别：茶叶及相关制品，覆盖精制茶加工。',
    image: IMG.factory,
  },
  {
    id: 'tea-cert-test',
    name: '出厂检验报告',
    issuer: '临沧市食品药品检验所',
    no: 'JY2026-0412-118',
    issuedAt: '2026-10-20',
    expiresAt: '2027-04-19',
    status: 'valid',
    summary: '检验项目 12 项，铅、农药残留、微生物指标均符合标准要求。',
    image: IMG.factory,
  },
]

const teaCompanies: TraceCompany[] = [
  {
    id: 'c-tea-1',
    name: '双江春山茶叶专业合作社',
    role: '原料主体',
    stage: 'origin',
    creditCode: '93530925MA6K8X2L4Q',
    address: '云南省临沧市双江县勐库镇冰岛村',
    contact: '李先生',
    phone: '0883-7621888',
    tags: ['有机认证', '合作 8 年', '自有基地'],
    verified: true,
  },
  {
    id: 'c-tea-2',
    name: '临沧山野纪茶业有限公司',
    role: '生产厂家',
    stage: 'manufacture',
    creditCode: '91530902MA6P7Y9K21',
    address: '云南省临沧市临翔区生物产业园区 3 栋',
    contact: '张女士',
    phone: '0883-2146606',
    tags: ['SC 生产许可', '十万级洁净车间'],
    verified: true,
  },
  {
    id: 'c-tea-3',
    name: '昆明云岭商贸有限公司',
    role: '销售渠道',
    stage: 'distribution',
    creditCode: '91530100MA6MW3D58H',
    address: '云南省昆明市经开区物流园 B7 库',
    contact: '王先生',
    phone: '0871-68123300',
    tags: ['区域总代', '恒温仓储'],
    verified: true,
  },
  {
    id: 'c-tea-4',
    name: '山野纪体验店 · 杭州湖滨 in77',
    role: '零售终端',
    stage: 'retail',
    creditCode: '92330102MA2K7F1X8B',
    address: '浙江省杭州市上城区湖滨银泰 in77 C 区 1F-0821',
    contact: '陈女士',
    phone: '0571-87182600',
    tags: ['授权门店', '支持验真'],
    verified: true,
  },
]

/* ============================ 产品二：鲜牛乳 ============================ */

const milkNodes: TraceNode[] = [
  {
    id: 'milk-origin',
    stage: 'origin',
    title: '牧场机械化挤奶',
    org: '额尔古纳雪山牧场 7 号牛舍',
    time: '2026-06-01 05:20',
    location: '内蒙古自治区呼伦贝尔市额尔古纳市',
    address: '额尔古纳市上库力乡雪山牧场 7 号牛舍',
    operator: '牧场主管 包额尔敦',
    description:
      '奶牛实行分群管理，挤奶前完成乳区清洁与弃头奶检测。生鲜乳经板式换热器迅速降温至 4℃ 以下，同步录入产量与健康档案。',
    metrics: [
      { label: '存栏规模', value: '1,200', unit: '头' },
      { label: '当日产量', value: '28.6', unit: 't' },
      { label: '菌落总数', value: '1.2', unit: '万 CFU/mL', tone: 'brand' },
      { label: '体细胞数', value: '18', unit: '万/mL' },
    ],
    images: [IMG.dairyFarm],
    batchNo: 'RM20260601-07',
    status: 'done',
  },
  {
    id: 'milk-supply',
    stage: 'supply',
    title: '生鲜乳冷链集运',
    org: '雪山牧场冷链集运中心',
    time: '2026-06-01 07:40',
    location: '内蒙古自治区呼伦贝尔市额尔古纳市',
    address: '上库力乡冷链集运中心 2 号站台',
    operator: '押运员 孙志强',
    description:
      '奶罐车经 CIP 清洗消毒后装车，铅封编号现场登记。运输全程 2–4℃ 冷链，温度曲线每 5 分钟上传一次。',
    metrics: [
      { label: '罐车编号', value: '蒙E·A8821' },
      { label: '装车温度', value: '3.2', unit: '℃', tone: 'brand' },
      { label: '运输时长', value: '1.5', unit: 'h' },
      { label: '铅封号', value: 'NM0601-07' },
    ],
    images: [IMG.coldChain],
    batchNo: 'RM20260601-07',
    status: 'done',
  },
  {
    id: 'milk-manufacture',
    stage: 'manufacture',
    title: '巴氏杀菌与灌装',
    org: '呼伦贝尔雪山乳业有限公司',
    time: '2026-06-01 12:30',
    location: '内蒙古自治区呼伦贝尔市海拉尔区',
    address: '海拉尔区乳业产业园 1 号车间',
    operator: '生产主管 刘海峰',
    description:
      '生鲜乳经净乳、均质后采用 85℃ / 15s 巴氏杀菌，无菌灌装并赋码。本批次完成蛋白质、脂肪、非脂乳固体及微生物检测。',
    metrics: [
      { label: '杀菌工艺', value: '85℃ / 15s' },
      { label: '蛋白质', value: '3.6', unit: 'g/100mL', tone: 'brand' },
      { label: '脂肪', value: '4.1', unit: 'g/100mL' },
      { label: '出厂检验', value: '合格', tone: 'brand' },
    ],
    images: [IMG.factory],
    batchNo: 'B20260601-NM12',
    certIds: ['milk-cert-test', 'milk-cert-trans'],
    status: 'done',
  },
  {
    id: 'milk-distribution',
    stage: 'distribution',
    title: '华北冷链分拨',
    org: '雪山乳业华北冷链分拨中心',
    time: '2026-06-02 21:10',
    location: '北京市顺义区',
    address: '顺义区空港冷链物流园 C 库',
    operator: '分拨主管 赵磊',
    description:
      '全程 -2–4℃ 冷链分拨，库内温度每 10 分钟采集一次。出库前复核批次与剩余保质期，低于 70% 保质期的商品不得发往门店。',
    metrics: [
      { label: '冷库温度', value: '-2 ~ 4', unit: '℃' },
      { label: '分拨数量', value: '6,400', unit: '瓶' },
      { label: '在库时长', value: '9', unit: 'h' },
      { label: '温度记录', value: '连续 21 条' },
    ],
    images: [IMG.warehouse],
    batchNo: 'B20260601-NM12',
    status: 'done',
  },
  {
    id: 'milk-retail',
    stage: 'retail',
    title: '冷藏柜上架',
    org: '便利蜂 · 望京 SOHO 店',
    time: '2026-06-03 06:50',
    location: '北京市朝阳区望京 SOHO',
    address: '望京 SOHO T1 座 1F-1132',
    operator: '店长 周敏',
    description:
      '到店后立即入冷藏柜，验收记录柜温与到货温度。商品价签同步展示溯源码，消费者可直接扫码查看本批次全链路。',
    metrics: [
      { label: '门店编号', value: 'BJ-1132' },
      { label: '上架数量', value: '24', unit: '瓶' },
      { label: '柜温', value: '3.8', unit: '℃', tone: 'brand' },
      { label: '零售价', value: '32.8', unit: '元' },
    ],
    images: [IMG.retail],
    batchNo: 'B20260601-NM12',
    status: 'done',
  },
  {
    id: 'milk-user',
    stage: 'user',
    title: '消费者签收',
    org: '终端消费者',
    time: '2026-06-03 08:15',
    location: '北京市朝阳区',
    address: '门店自提',
    description:
      '消费者购买后完成首次扫码验真。此时距生产 52 小时，处于 15 天保质期内的最佳饮用区间。',
    metrics: [
      { label: '签收方式', value: '门店自提' },
      { label: '距生产', value: '52', unit: '小时' },
      { label: '首次查询', value: '2026-06-03 08:15' },
      { label: '查询次数', value: '1', unit: '次', tone: 'brand' },
    ],
    images: [IMG.doorstep],
    status: 'done',
  },
]

const milkCerts: TraceCert[] = [
  {
    id: 'milk-cert-test',
    name: '出厂检验报告',
    issuer: '呼伦贝尔市食品检验检测中心',
    no: 'JY2026-0601-226',
    issuedAt: '2026-06-01',
    expiresAt: '2027-05-31',
    status: 'valid',
    summary: '检验项目 9 项，蛋白质、脂肪、菌落总数、大肠菌群均符合 GB 19645 要求。',
    image: IMG.factory,
  },
  {
    id: 'milk-cert-trans',
    name: '冷链运输温度记录单',
    issuer: '雪山乳业质量部',
    no: 'CC2026-1101-07',
    issuedAt: '2026-11-01',
    expiresAt: '2026-12-01',
    status: 'expiring',
    summary: '全程温度 2.6–3.9℃，未出现超温断链记录，共采集温度点 186 个。',
    image: IMG.coldChain,
  },
  {
    id: 'milk-cert-permit',
    name: '生鲜乳收购许可证',
    issuer: '内蒙古自治区农牧厅',
    no: 'NMG-SX-2024-0617',
    issuedAt: '2024-07-01',
    expiresAt: '2027-06-30',
    status: 'valid',
    summary: '许可范围：生鲜乳收购、运输，覆盖雪山牧场 7 号牛舍。',
    image: IMG.dairyFarm,
  },
]

const milkCompanies: TraceCompany[] = [
  {
    id: 'c-milk-1',
    name: '额尔古纳雪山牧场有限公司',
    role: '原料主体',
    stage: 'origin',
    creditCode: '91150784MA0Q2K7T3D',
    address: '内蒙古自治区呼伦贝尔市额尔古纳市上库力乡',
    contact: '包先生',
    phone: '0470-6823100',
    tags: ['标准化牧场', '自繁自养'],
    verified: true,
  },
  {
    id: 'c-milk-2',
    name: '呼伦贝尔雪山乳业有限公司',
    role: '生产厂家',
    stage: 'manufacture',
    creditCode: '91150702MA0R8N2B6X',
    address: '内蒙古自治区呼伦贝尔市海拉尔区乳业产业园 1 号',
    contact: '刘先生',
    phone: '0470-8226611',
    tags: ['SC 生产许可', '巴氏杀菌'],
    verified: true,
  },
  {
    id: 'c-milk-3',
    name: '雪山乳业华北冷链分拨中心',
    role: '销售渠道',
    stage: 'distribution',
    creditCode: '91110113MA01T5J92W',
    address: '北京市顺义区空港冷链物流园 C 库',
    contact: '赵先生',
    phone: '010-80491288',
    tags: ['全程冷链', '24 小时达'],
    verified: true,
  },
  {
    id: 'c-milk-4',
    name: '便利蜂 · 望京 SOHO 店',
    role: '零售终端',
    stage: 'retail',
    creditCode: '91110105MA00X7C41N',
    address: '北京市朝阳区望京 SOHO T1 座 1F-1132',
    contact: '周女士',
    phone: '010-64708866',
    tags: ['授权门店', '冷藏陈列'],
    verified: true,
  },
]

/* ============================ 产品三：五常大米 ============================ */

const riceNodes: TraceNode[] = [
  {
    id: 'rice-origin',
    stage: 'origin',
    title: '稻田机械收割',
    org: '民乐朝鲜族乡 12 号稻田',
    time: '2026-09-28 06:40',
    location: '黑龙江省哈尔滨市五常市民乐朝鲜族乡',
    address: '民乐乡 12 号地块（260 亩）',
    operator: '种植户 金东哲',
    description:
      '水稻完熟期适期收割，联合收割机作业并同步记录地块、品种与产量。收割后 6 小时内运抵收储库，避免田间发热。',
    metrics: [
      { label: '种植面积', value: '260', unit: '亩' },
      { label: '品种', value: '稻花香 2 号' },
      { label: '收割含水率', value: '17.8', unit: '%' },
      { label: '地块产量', value: '148', unit: 't', tone: 'brand' },
    ],
    images: [IMG.ricePaddy],
    batchNo: 'HD20260928-12',
    status: 'done',
  },
  {
    id: 'rice-supply',
    stage: 'supply',
    title: '烘干入仓与收储',
    org: '五常民乐粮食收储库',
    time: '2026-09-28 15:10',
    location: '黑龙江省哈尔滨市五常市民乐乡',
    address: '民乐乡粮库 7 号平房仓',
    operator: '仓储员 朴成浩',
    description:
      '低温循环烘干至安全水分后入仓，仓内温湿度实时监测。入库前完成水分、杂质、出糙率等基础指标检验。',
    metrics: [
      { label: '烘干温度', value: '42', unit: '℃' },
      { label: '入库数量', value: '142', unit: 't' },
      { label: '仓号', value: 'HL-07' },
      { label: '入库等级', value: '一等', tone: 'brand' },
    ],
    images: [IMG.warehouse],
    batchNo: 'HD20260928-12',
    certIds: ['rice-cert-origin'],
    status: 'done',
  },
  {
    id: 'rice-manufacture',
    stage: 'manufacture',
    title: '砻谷碾米与包装',
    org: '五常稻源米业有限公司',
    time: '2026-10-08 08:30',
    location: '黑龙江省哈尔滨市五常市工业园区',
    address: '五常市米业产业园 5 号车间',
    operator: '生产主管 李国栋',
    description:
      '采用轻碾工艺保留胚芽层，色选与磁选双重除杂后充氮包装。出厂前检测加工精度、碎米率、水分与重金属指标。',
    metrics: [
      { label: '出米率', value: '68.4', unit: '%' },
      { label: '碎米率', value: '4.1', unit: '%' },
      { label: '含水率', value: '14.6', unit: '%' },
      { label: '出厂检验', value: '合格', tone: 'brand' },
    ],
    images: [IMG.factory],
    batchNo: 'B20261008-HL05',
    certIds: ['rice-cert-green', 'rice-cert-test'],
    status: 'done',
  },
  {
    id: 'rice-distribution',
    stage: 'distribution',
    title: '区域分销与仓储',
    org: '沈阳北方粮油经销有限公司',
    time: '2026-10-12 11:20',
    location: '辽宁省沈阳市于洪区',
    address: '于洪区粮油物流园 4 号库',
    operator: '仓储主管 高鹏',
    description:
      '成品经铁路与汽运联运至东北、华东区域仓，仓储环境保持通风干燥，离墙离地堆放，防潮防虫。',
    metrics: [
      { label: '入库数量', value: '3,200', unit: '袋' },
      { label: '仓内温度', value: '18', unit: '℃' },
      { label: '仓内湿度', value: '55', unit: '%RH' },
      { label: '运输方式', value: '铁路 + 汽运' },
    ],
    images: [IMG.warehouse],
    batchNo: 'B20261008-HL05',
    status: 'done',
  },
  {
    id: 'rice-retail',
    stage: 'retail',
    title: '商超上架',
    org: '永辉超市 · 杭州西湖店',
    time: '2026-10-20 09:40',
    location: '浙江省杭州市西湖区',
    address: '西湖区文三路 288 号 B1 粮油区',
    operator: '理货主管 吴倩',
    description:
      '门店验收核对批次与包装完好度后上架，粮油区离地陈列。价签与溯源海报同步展示扫码入口。',
    metrics: [
      { label: '门店编号', value: 'HZ-0216' },
      { label: '上架数量', value: '120', unit: '袋' },
      { label: '零售价', value: '98', unit: '元' },
      { label: '陈列区域', value: '粮油区' },
    ],
    images: [IMG.retail],
    batchNo: 'B20261008-HL05',
    status: 'done',
  },
  {
    id: 'rice-user',
    stage: 'user',
    title: '消费者签收',
    org: '终端消费者',
    time: '2026-10-26 18:30',
    location: '浙江省杭州市余杭区',
    address: '线上订单 · 次日达配送',
    description:
      '消费者线上下单后由区域仓直发，次日送达。签收后扫码查看种植、收储、加工与流通全过程。',
    metrics: [
      { label: '配送方式', value: '次日达' },
      { label: '签收人', value: '本人签收' },
      { label: '首次查询', value: '2026-10-26 18:30' },
      { label: '查询次数', value: '2', unit: '次', tone: 'brand' },
    ],
    images: [IMG.doorstep],
    status: 'done',
  },
]

const riceCerts: TraceCert[] = [
  {
    id: 'rice-cert-green',
    name: '绿色食品认证证书',
    issuer: '中国绿色食品发展中心',
    no: 'LB-03-2409121511A',
    issuedAt: '2025-03-20',
    expiresAt: '2028-03-19',
    status: 'valid',
    summary: '认证产品：稻花香大米（5kg 装），产地环境与投入品符合绿色食品标准。',
    image: IMG.ricePaddy,
  },
  {
    id: 'rice-cert-test',
    name: '出厂检验报告',
    issuer: '哈尔滨市粮油质量检测中心',
    no: 'JY2026-1008-093',
    issuedAt: '2026-10-10',
    expiresAt: '2027-04-09',
    status: 'valid',
    summary: '检验项目 11 项，水分、杂质、黄粒米、重金属镉均符合 GB/T 19266 要求。',
    image: IMG.factory,
  },
  {
    id: 'rice-cert-origin',
    name: '产地证明',
    issuer: '五常市农业农村局',
    no: 'WC-CD-2026-0912',
    issuedAt: '2026-09-29',
    expiresAt: '2027-09-28',
    status: 'valid',
    summary: '证明本批次稻谷来源于五常市民乐乡 12 号地块，属五常大米地理标志保护范围。',
    image: IMG.ricePaddy,
  },
]

const riceCompanies: TraceCompany[] = [
  {
    id: 'c-rice-1',
    name: '五常市民乐金稻种植专业合作社',
    role: '原料主体',
    stage: 'origin',
    creditCode: '93230184MA1B7K3N8P',
    address: '黑龙江省哈尔滨市五常市民乐朝鲜族乡',
    contact: '金先生',
    phone: '0451-53581234',
    tags: ['地理标志', '订单农业'],
    verified: true,
  },
  {
    id: 'c-rice-2',
    name: '五常稻源米业有限公司',
    role: '生产厂家',
    stage: 'manufacture',
    creditCode: '91230184MA1C9T6R2L',
    address: '黑龙江省哈尔滨市五常市米业产业园 5 号',
    contact: '李先生',
    phone: '0451-53586688',
    tags: ['绿色食品', '充氮保鲜'],
    verified: true,
  },
  {
    id: 'c-rice-3',
    name: '沈阳北方粮油经销有限公司',
    role: '销售渠道',
    stage: 'distribution',
    creditCode: '91210114MA0Y4H8K6S',
    address: '辽宁省沈阳市于洪区粮油物流园 4 号库',
    contact: '高先生',
    phone: '024-25361900',
    tags: ['区域经销', '铁路联运'],
    verified: true,
  },
  {
    id: 'c-rice-4',
    name: '永辉超市 · 杭州西湖店',
    role: '零售终端',
    stage: 'retail',
    creditCode: '91330106MA2B7Q1W3E',
    address: '浙江省杭州市西湖区文三路 288 号 B1',
    contact: '吴女士',
    phone: '0571-88022866',
    tags: ['连锁商超', '支持验真'],
    verified: true,
  },
]

/* ============================ 溯源产品汇总 ============================ */

export const TRACE_PRODUCTS: TraceProduct[] = [
  {
    traceCode: 'LK2026CN05001234',
    name: '高山云雾古树红茶',
    brand: '山野纪',
    spec: '100g / 罐',
    category: '茶叶',
    thumb: IMG.teaProduct,
    batchNo: 'B20260412-YN03',
    productionDate: '2026-04-18',
    expiryDate: '2028-04-17',
    shelfLife: '36 个月',
    origin: '云南省临沧市双江县勐库镇',
    price: '¥268',
    summary: [
      { label: '原料产地', value: '云南 · 勐库' },
      { label: '工艺', value: '古树全发酵' },
      { label: '质检结论', value: '合格', tone: 'brand' },
      { label: '链路节点', value: '6 个' },
    ],
    nodes: teaNodes,
    certs: teaCerts,
    companies: teaCompanies,
    block: {
      chain: '长安链 · 溯源存证',
      txHash: '0x7f3a9c41d8b2e6f05a1c73bd94e8a2f61c0d5b7e',
      height: '28,461,902',
      time: '2026-05-02 19:12:41',
    },
    stats: {
      nodeCount: 6,
      durationDays: 27,
      distanceKm: 2860,
      scanCount: 3,
      firstScanAt: '2026-05-02 19:12',
      lastScanAt: '2026-05-06 10:38',
    },
  },
  {
    traceCode: 'LK2026D01004567',
    name: '雪山牧场 低温鲜牛乳',
    brand: '雪山牧场',
    spec: '950mL / 瓶',
    category: '乳制品',
    thumb: IMG.milkProduct,
    batchNo: 'B20260601-NM12',
    productionDate: '2026-06-01',
    expiryDate: '2026-06-16',
    shelfLife: '15 天',
    origin: '内蒙古呼伦贝尔额尔古纳市',
    price: '¥32.8',
    summary: [
      { label: '奶源基地', value: '呼伦贝尔' },
      { label: '工艺', value: '巴氏杀菌' },
      { label: '质检结论', value: '合格', tone: 'brand' },
      { label: '链路节点', value: '6 个' },
    ],
    nodes: milkNodes,
    certs: milkCerts,
    companies: milkCompanies,
    block: {
      chain: '长安链 · 溯源存证',
      txHash: '0x2b8e5d9147cae03f6d28ab5c71e94d0f83a6c25b',
      height: '28,902,471',
      time: '2026-06-03 08:15:09',
    },
    stats: {
      nodeCount: 6,
      durationDays: 2,
      distanceKm: 2180,
      scanCount: 1,
      firstScanAt: '2026-06-03 08:15',
      lastScanAt: '2026-06-03 08:15',
    },
  },
  {
    traceCode: 'LK2026R08007890',
    name: '五常稻花香 2 号 当季新米',
    brand: '稻源',
    spec: '5kg / 袋',
    category: '粮油',
    thumb: IMG.riceProduct,
    batchNo: 'B20261008-HL05',
    productionDate: '2026-10-08',
    expiryDate: '2027-10-07',
    shelfLife: '12 个月',
    origin: '黑龙江省哈尔滨市五常市民乐朝鲜族乡',
    price: '¥98',
    summary: [
      { label: '产地', value: '五常 · 民乐' },
      { label: '品种', value: '稻花香 2 号' },
      { label: '质检结论', value: '合格', tone: 'brand' },
      { label: '链路节点', value: '6 个' },
    ],
    nodes: riceNodes,
    certs: riceCerts,
    companies: riceCompanies,
    block: {
      chain: '长安链 · 溯源存证',
      txHash: '0x94c17e2f5ab8d0346e70cb91f2d84a6c05b3e719',
      height: '29,118,640',
      time: '2026-10-26 18:30:52',
    },
    stats: {
      nodeCount: 6,
      durationDays: 28,
      distanceKm: 2340,
      scanCount: 2,
      firstScanAt: '2026-10-26 18:30',
      lastScanAt: '2026-10-28 09:04',
    },
  },
]

export const SAMPLE_CODES = TRACE_PRODUCTS.map((item) => ({
  code: item.traceCode,
  name: item.name,
  category: item.category,
}))

/** 平台核心指标（运营看板） */
export const PLATFORM_STATS: Array<{
  label: string
  value: string
  unit: string
  delta: string
  hint: string
  tone?: 'danger'
}> = [
  { label: '接入主体', value: '12,860', unit: '家', delta: '+128', hint: '较上月新增' },
  { label: '累计溯源查询', value: '386.4', unit: '万次', delta: '+12.8%', hint: '环比增长' },
  { label: '上链存证率', value: '100', unit: '%', delta: '全量上链', hint: '实时存证' },
  { label: '异常扫码预警', value: '12', unit: '条', delta: '3 条待处理', hint: '近 24 小时', tone: 'danger' },
]

export const KPI_SPARKS: number[][] = [
  [18, 21, 19, 26, 24, 29, 33],
  [22, 26, 24, 31, 29, 36, 38],
  [12, 12, 13, 12, 13, 13, 13],
  [8, 12, 9, 14, 11, 15, 12],
]

/* ============================ 批次数据 ============================ */

export const BATCHES: Batch[] = [
  {
    id: 'b-01',
    batchNo: 'B20261008-HL05',
    productName: '五常稻花香 2 号 当季新米',
    productCode: 'LK2026R08007890',
    brand: '稻源',
    category: '粮油',
    specification: '5kg / 袋',
    thumb: IMG.riceProduct,
    productionDate: '2026-10-08',
    expiryDate: '2027-10-07',
    quantity: 3200,
    unit: '袋',
    progress: 6,
    currentNode: 'user',
    status: 'done',
    updatedAt: '2026-10-26 18:30',
  },
  {
    id: 'b-02',
    batchNo: 'B20260412-YN03',
    productName: '高山云雾古树红茶',
    productCode: 'LK2026CN05001234',
    brand: '山野纪',
    category: '茶叶',
    specification: '100g / 罐',
    thumb: IMG.teaProduct,
    productionDate: '2026-04-18',
    expiryDate: '2028-04-17',
    quantity: 1200,
    unit: '罐',
    progress: 6,
    currentNode: 'user',
    status: 'done',
    updatedAt: '2026-05-02 19:12',
  },
  {
    id: 'b-03',
    batchNo: 'B20260601-NM12',
    productName: '雪山牧场 低温鲜牛乳',
    productCode: 'LK2026D01004567',
    brand: '雪山牧场',
    category: '乳制品',
    specification: '950mL / 瓶',
    thumb: IMG.milkProduct,
    productionDate: '2026-06-01',
    expiryDate: '2026-06-16',
    quantity: 6400,
    unit: '瓶',
    progress: 6,
    currentNode: 'user',
    status: 'done',
    updatedAt: '2026-06-03 08:15',
  },
  {
    id: 'b-04',
    batchNo: 'B20261026-HL06',
    productName: '五常稻花香 2 号 当季新米',
    productCode: 'LK2026R08007890',
    brand: '稻源',
    category: '粮油',
    specification: '5kg / 袋',
    thumb: IMG.riceProduct,
    productionDate: '2026-10-26',
    expiryDate: '2027-10-25',
    quantity: 2600,
    unit: '袋',
    progress: 4,
    currentNode: 'retail',
    status: 'active',
    updatedAt: '2026-11-01 16:42',
  },
  {
    id: 'b-05',
    batchNo: 'B20261030-YN04',
    productName: '高山云雾古树红茶 · 秋茶',
    productCode: 'LK2026CN05001234',
    brand: '山野纪',
    category: '茶叶',
    specification: '100g / 罐',
    thumb: IMG.teaProduct,
    productionDate: '2026-10-30',
    expiryDate: '2029-10-29',
    quantity: 900,
    unit: '罐',
    progress: 3,
    currentNode: 'manufacture',
    status: 'active',
    updatedAt: '2026-11-02 09:18',
  },
  {
    id: 'b-06',
    batchNo: 'B20261101-NM13',
    productName: '雪山牧场 低温鲜牛乳',
    productCode: 'LK2026D01004567',
    brand: '雪山牧场',
    category: '乳制品',
    specification: '950mL / 瓶',
    thumb: IMG.milkProduct,
    productionDate: '2026-11-01',
    expiryDate: '2026-11-16',
    quantity: 5200,
    unit: '瓶',
    progress: 2,
    currentNode: 'supply',
    status: 'active',
    updatedAt: '2026-11-02 06:35',
  },
  {
    id: 'b-07',
    batchNo: 'B20261028-YN02',
    productName: '高山云雾古树红茶',
    productCode: 'LK2026CN05001234',
    brand: '山野纪',
    category: '茶叶',
    specification: '100g / 罐',
    thumb: IMG.teaProduct,
    productionDate: '2026-10-28',
    expiryDate: '2029-10-27',
    quantity: 680,
    unit: '罐',
    progress: 2,
    currentNode: 'supply',
    status: 'risk',
    updatedAt: '2026-10-31 21:05',
  },
  {
    id: 'b-08',
    batchNo: 'B20261020-HL04',
    productName: '五常稻花香 2 号 当季新米',
    productCode: 'LK2026R08007890',
    brand: '稻源',
    category: '粮油',
    specification: '5kg / 袋',
    thumb: IMG.riceProduct,
    productionDate: '2026-10-20',
    expiryDate: '2027-10-19',
    quantity: 1800,
    unit: '袋',
    progress: 5,
    currentNode: 'user',
    status: 'active',
    updatedAt: '2026-11-01 11:26',
  },
  {
    id: 'b-09',
    batchNo: 'B20261102-NM14',
    productName: '雪山牧场 低温鲜牛乳',
    productCode: 'LK2026D01004567',
    brand: '雪山牧场',
    category: '乳制品',
    specification: '950mL / 瓶',
    thumb: IMG.milkProduct,
    productionDate: '2026-11-02',
    expiryDate: '2026-11-17',
    quantity: 4800,
    unit: '瓶',
    progress: 0,
    currentNode: 'origin',
    status: 'pending',
    updatedAt: '2026-11-02 05:10',
  },
]

/* ============================ 溯源码数据 ============================ */

const codeSeed: Array<[string, number, CodeItem['status'], number, string, string]> = [
  ['LK2026CN05001234', 0, 'scanned', 3, '2026-05-02 19:12', '2026-04-18 10:20'],
  ['LK2026D01004567', 1, 'scanned', 1, '2026-06-03 08:15', '2026-06-01 15:02'],
  ['LK2026R08007890', 2, 'scanned', 2, '2026-10-26 18:30', '2026-10-09 09:44'],
  ['LK2026CN05001235', 0, 'active', 0, '', '2026-10-29 09:12'],
  ['LK2026CN05001236', 0, 'active', 0, '', '2026-10-29 09:12'],
  ['LK2026CN05001237', 0, 'idle', 0, '', '2026-10-30 14:26'],
  ['LK2026CN05001238', 0, 'idle', 0, '', '2026-10-30 14:26'],
  ['LK2026D01004568', 1, 'scanned', 1, '2026-11-01 20:14', '2026-10-31 16:40'],
  ['LK2026D01004569', 1, 'active', 0, '', '2026-10-31 16:40'],
  ['LK2026D01004570', 1, 'idle', 0, '', '2026-11-01 08:05'],
  ['LK2026D01004571', 1, 'risk', 18, '2026-10-31 03:22', '2026-10-30 10:12'],
  ['LK2026R08007891', 2, 'scanned', 4, '2026-10-28 09:04', '2026-10-20 11:30'],
  ['LK2026R08007892', 2, 'scanned', 2, '2026-10-30 12:45', '2026-10-20 11:30'],
  ['LK2026R08007893', 2, 'active', 0, '', '2026-10-20 11:30'],
  ['LK2026R08007894', 2, 'idle', 0, '', '2026-10-21 09:18'],
  ['LK2026CN05001239', 0, 'idle', 0, '', '2026-11-01 10:00'],
  ['LK2026CN05001240', 0, 'active', 0, '', '2026-11-01 10:00'],
  ['LK2026D01004572', 1, 'active', 0, '', '2026-11-01 17:22'],
  ['LK2026R08007895', 2, 'active', 0, '', '2026-11-02 08:12'],
  ['LK2026R08007896', 2, 'idle', 0, '', '2026-11-02 08:12'],
  ['LK2026CN05001241', 0, 'risk', 27, '2026-10-29 02:10', '2026-10-25 13:00'],
  ['LK2026D01004573', 1, 'scanned', 1, '2026-11-02 07:34', '2026-11-01 19:40'],
  ['LK2026R08007897', 2, 'scanned', 1, '2026-11-02 10:02', '2026-11-01 15:30'],
  ['LK2026CN05001242', 0, 'scanned', 2, '2026-11-01 21:48', '2026-10-31 10:15'],
]

export const INITIAL_CODES: CodeItem[] = codeSeed.map(([code, index, status, scans, firstScanAt, createdAt]) => {
  const product = TRACE_PRODUCTS[index]
  return {
    code,
    productName: product.name,
    productCode: product.traceCode,
    batchNo: product.batchNo,
    status,
    scans,
    firstScanAt,
    createdAt,
  }
})

/* ============================ 主体数据 ============================ */

const productCompanies = TRACE_PRODUCTS.flatMap((product) =>
  product.companies.map((company) => ({ company, product }))
)

const extraEntities: Entity[] = [
  {
    id: 'e-extra-1',
    name: '杭州云栖果蔬种植基地',
    role: '原料主体',
    stage: 'origin',
    creditCode: '92330106MA2H8K4P1C',
    address: '浙江省杭州市西湖区双浦镇云栖路 18 号',
    contact: '沈先生',
    phone: '0571-87652100',
    tags: ['绿色种植', '直采基地'],
    verified: true,
    productCount: 6,
    joinedAt: '2025-11-12',
  },
  {
    id: 'e-extra-2',
    name: '嘉兴禾丰冷链物流有限公司',
    role: '供应渠道',
    stage: 'supply',
    creditCode: '91330402MA2CX8R63N',
    address: '浙江省嘉兴市经开区物流园 9 号库',
    contact: '许女士',
    phone: '0573-82671188',
    tags: ['全程冷链', 'A 级物流'],
    verified: true,
    productCount: 12,
    joinedAt: '2025-08-20',
  },
  {
    id: 'e-extra-3',
    name: '苏州鲜食代食品有限公司',
    role: '生产厂家',
    stage: 'manufacture',
    creditCode: '91320505MA1WQ7T92K',
    address: '江苏省苏州市高新区食品产业园 3 号楼',
    contact: '何先生',
    phone: '0512-66881230',
    tags: ['SC 生产许可', 'HACCP'],
    verified: true,
    productCount: 9,
    joinedAt: '2024-12-03',
  },
  {
    id: 'e-extra-4',
    name: '上海盒马鲜生 · 静安店',
    role: '零售终端',
    stage: 'retail',
    creditCode: '91310106MA1FY2T58R',
    address: '上海市静安区南京西路 1688 号 B1',
    contact: '范女士',
    phone: '021-62881200',
    tags: ['连锁零售', '支持验真'],
    verified: true,
    productCount: 18,
    joinedAt: '2025-03-15',
  },
]

export const ENTITIES: Entity[] = [
  ...productCompanies.map(({ company, product }, index) => ({
    ...company,
    productCount: 3 + (index % 5) * 2,
    joinedAt: ['2023-04-18', '2022-09-06', '2024-01-22', '2025-06-11'][index % 4],
  })),
  ...extraEntities,
]

/* ============================ 凭证数据 ============================ */

const certExtra: CertItem[] = [
  {
    id: 'cert-retail-license',
    name: '食品经营许可证',
    issuer: '杭州市市场监督管理局',
    no: 'JY13301020188215',
    issuedAt: '2025-11-16',
    expiresAt: '2026-11-15',
    status: 'expiring',
    summary: '经营项目：预包装食品销售（含冷藏冷冻食品），覆盖线下门店与线上销售。',
    image: IMG.retail,
    entity: '山野纪体验店 · 杭州湖滨 in77',
    productName: '高山云雾古树红茶',
    stage: 'retail',
  },
  {
    id: 'cert-organic-convert',
    name: '有机转换认证证书',
    issuer: '中绿华夏有机产品认证中心',
    no: '100OP2300788',
    issuedAt: '2024-11-01',
    expiresAt: '2026-10-31',
    status: 'expired',
    summary: '认证范围：茶叶种植（转换期），有效期届满，需完成再认证后方可继续使用标识。',
    image: IMG.teaGarden,
    entity: '双江春山茶叶专业合作社',
    productName: '高山云雾古树红茶',
    stage: 'origin',
  },
  {
    id: 'cert-coldchain-check',
    name: '冷链温控抽检报告',
    issuer: '北京市食品检验研究院',
    no: 'CCJC-2026-1101-02',
    issuedAt: '2026-11-01',
    expiresAt: '2026-11-21',
    status: 'expiring',
    summary: '抽检 12 个温度采集点，全程处于 2–4℃ 区间，符合冷链运输要求。',
    image: IMG.coldChain,
    entity: '雪山乳业华北冷链分拨中心',
    productName: '雪山牧场 低温鲜牛乳',
    stage: 'distribution',
  },
]

export const CERTS: CertItem[] = [
  ...TRACE_PRODUCTS.flatMap((product) =>
    product.certs.map((cert) => {
      const node = product.nodes.find((item) => item.certIds?.includes(cert.id))
      return {
        ...cert,
        entity: node?.org ?? '平台存证主体',
        productName: product.name,
        stage: node?.stage ?? 'manufacture',
      }
    })
  ),
  ...certExtra,
]

const certStatusOf = (cert: CertItem): CertStatus => {
  const days = Math.ceil((new Date(`${cert.expiresAt}T23:59:59`).getTime() - Date.now()) / 86400000)
  if (days < 0) return 'expired'
  if (days <= 30) return 'expiring'
  return 'valid'
}

CERTS.forEach((cert) => {
  cert.status = certStatusOf(cert)
})

/* ============================ 风险与动态 ============================ */

export const ALERTS: AlertItem[] = [
  {
    id: 'al-01',
    title: '同一溯源码异地高频扫码',
    desc: 'LK2026CN05001241 在 2 小时内被 4 个省份扫码 27 次，疑似包装复制。',
    level: 'high',
    time: '2026-11-02 10:24',
    handled: false,
  },
  {
    id: 'al-02',
    title: '未激活溯源码被查询',
    desc: '批次 B20261028-YN02 有 6 枚未激活码被扫码查询，请核查赋码环节。',
    level: 'medium',
    time: '2026-11-02 08:16',
    handled: false,
  },
  {
    id: 'al-03',
    title: '凭证即将到期',
    desc: '3 张凭证将在 30 天内到期，其中 1 张为门店食品经营许可证。',
    level: 'medium',
    time: '2026-11-01 18:00',
    handled: false,
  },
  {
    id: 'al-04',
    title: '冷链温度短时超限',
    desc: 'B20261101-NM13 运输途中出现 6.2℃ 记录 2 次，已自动生成复核任务。',
    level: 'low',
    time: '2026-11-01 14:32',
    handled: true,
  },
]

export const ANOMALIES: AnomalyItem[] = [
  {
    id: 'an-01',
    code: 'LK2026CN05001241',
    productName: '高山云雾古树红茶',
    region: '广东 · 深圳',
    scans: 27,
    type: '异地高频扫码',
    level: 'high',
    time: '2026-11-02 10:24',
    handled: false,
  },
  {
    id: 'an-02',
    code: 'LK2026D01004571',
    productName: '雪山牧场 低温鲜牛乳',
    region: '江苏 · 苏州',
    scans: 18,
    type: '短时重复扫码',
    level: 'medium',
    time: '2026-11-01 21:08',
    handled: false,
  },
  {
    id: 'an-03',
    code: 'LK2026R08007896',
    productName: '五常稻花香 2 号 当季新米',
    region: '浙江 · 杭州',
    scans: 9,
    type: '未激活码查询',
    level: 'medium',
    time: '2026-11-01 16:45',
    handled: false,
  },
  {
    id: 'an-04',
    code: 'LK2026CN05001238',
    productName: '高山云雾古树红茶',
    region: '北京 · 朝阳',
    scans: 6,
    type: '跨区域扫码',
    level: 'low',
    time: '2026-10-31 11:22',
    handled: true,
  },
  {
    id: 'an-05',
    code: 'LK2026R08007892',
    productName: '五常稻花香 2 号 当季新米',
    region: '上海 · 浦东',
    scans: 5,
    type: '扫码设备异常',
    level: 'low',
    time: '2026-10-30 19:36',
    handled: true,
  },
]

/** 最新链路动态：由三个产品的节点按时间倒序生成 */
export const ACTIVITIES: ActivityItem[] = TRACE_PRODUCTS.flatMap((product) =>
  product.nodes.map((node) => ({
    id: `${product.traceCode}-${node.id}`,
    productName: product.name,
    batchNo: node.batchNo ?? product.batchNo,
    stage: node.stage,
    title: node.title,
    org: node.org,
    time: node.time,
    txHash: product.block.txHash,
  }))
)
  .sort((a, b) => b.time.localeCompare(a.time))
  .slice(0, 9)

/* ============================ 图表数据 ============================ */

export const QUERY_TREND_30D = {
  labels: Array.from({ length: 30 }, (_, index) => {
    const date = new Date(2026, 9, 4 + index)
    return `${String(date.getMonth() + 1).padStart(2, '0')}/${String(date.getDate()).padStart(2, '0')}`
  }),
  data: [
    18240, 19680, 20120, 18960, 21480, 23620, 22840, 20640, 22180, 24860, 26120, 23940, 25480,
    27860, 26420, 24860, 27240, 29680, 28420, 30120, 28960, 31240, 29880, 32460, 31840, 33420,
    32680, 34260, 35120, 33420,
  ],
}

export const SCAN_TREND_30D = {
  labels: QUERY_TREND_30D.labels,
  data: [
    11840, 12460, 13020, 12180, 13960, 15240, 14860, 13520, 14280, 15860, 16620, 15480, 16240,
    17680, 16920, 15940, 17260, 18480, 17840, 18960, 18320, 19640, 18880, 20260, 19840, 20860,
    20420, 21480, 21960, 20840,
  ],
}

export const STAGE_SHARE = [
  { label: '原材料产地', value: 12840, unit: '节点', color: 'var(--brand)' },
  { label: '供应渠道', value: 11260, unit: '节点', color: '#2f9179' },
  { label: '生产厂家', value: 9860, unit: '节点', color: '#4fae93' },
  { label: '销售渠道', value: 8420, unit: '节点', color: '#75c3ac' },
  { label: '零售店', value: 7680, unit: '节点', color: '#9ed6c5' },
  { label: '用户手中', value: 6540, unit: '节点', color: '#c6e8dd' },
]

export const CATEGORY_SHARE: CategoryShare[] = [
  { label: '茶叶', value: 38, color: '#0f6b57' },
  { label: '乳制品', value: 26, color: '#2f9179' },
  { label: '粮油', value: 22, color: '#75c3ac' },
  { label: '果蔬', value: 9, color: '#d7a45c' },
  { label: '其他', value: 5, color: '#c9d0d8' },
]

export const REGION_STATS: RegionStat[] = [
  { region: '浙江省', value: 86420, ratio: 100 },
  { region: '广东省', value: 72180, ratio: 83 },
  { region: '江苏省', value: 64300, ratio: 74 },
  { region: '上海市', value: 58940, ratio: 68 },
  { region: '北京市', value: 52760, ratio: 61 },
  { region: '四川省', value: 41280, ratio: 48 },
  { region: '山东省', value: 38460, ratio: 44 },
  { region: '福建省', value: 32180, ratio: 37 },
]

export const HOURLY_SCANS = [
  820, 460, 320, 280, 360, 980, 2840, 4680, 6820, 7240, 6980, 6420, 5860, 6120, 6480, 6940,
  7280, 7620, 8240, 7860, 6420, 4380, 2640, 1480,
]

export const SCAN_CHANNELS = [
  { label: '微信扫一扫', value: 62, color: '#0f6b57' },
  { label: '支付宝扫码', value: 23, color: '#2f9179' },
  { label: '手动输入', value: 9, color: '#75c3ac' },
  { label: '小程序内查询', value: 6, color: '#d7a45c' },
]

export const PENDING_TASKS = [
  { label: '待复核批次', value: 2, unit: '个', trend: '需质检确认' },
  { label: '待审核主体', value: 6, unit: '家', trend: '工商信息核验中' },
  { label: '待签发凭证', value: 4, unit: '张', trend: '平均 1.2 天' },
]
