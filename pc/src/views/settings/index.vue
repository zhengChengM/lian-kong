<template>
  <div class="page">
    <PageHeader title="系统设置" desc="配置平台基础信息、通知策略与数据导出偏好">
      <template #actions>
        <span class="tag tag--line">当前版本 v0.1.0</span>
      </template>
    </PageHeader>

    <section class="grid grid--2-1">
      <article class="card panel">
        <div class="panel__head">
          <div>
            <h3>平台信息</h3>
            <p>对外展示与客户服务相关配置</p>
          </div>
          <span class="tag tag--brand">已认证企业</span>
        </div>

        <div class="form-grid">
          <div>
            <label class="form-label">平台名称</label>
            <input v-model="platform.name" class="form-input" />
          </div>
          <div>
            <label class="form-label">运营主体</label>
            <input v-model="platform.company" class="form-input" />
          </div>
          <div>
            <label class="form-label">客服热线</label>
            <input v-model="platform.hotline" class="form-input" />
          </div>
          <div>
            <label class="form-label">技术对接邮箱</label>
            <input v-model="platform.email" class="form-input" />
          </div>
          <div>
            <label class="form-label">数据保留期限</label>
            <select v-model="platform.retention" class="form-select">
              <option value="3">3 年</option>
              <option value="5">5 年</option>
              <option value="10">10 年</option>
              <option value="forever">永久保留</option>
            </select>
          </div>
          <div>
            <label class="form-label">默认时区</label>
            <select v-model="platform.timezone" class="form-select">
              <option value="Asia/Shanghai">（UTC+8）Asia/Shanghai</option>
              <option value="Asia/Tokyo">（UTC+9）Asia/Tokyo</option>
            </select>
          </div>
        </div>

        <div class="form-foot">
          <span>修改后将同步至移动端溯源页面的「帮助与关于」</span>
          <button class="btn btn--primary" type="button" @click="savePlatform">保存设置</button>
        </div>
      </article>

      <article class="card panel">
        <div class="panel__head">
          <div>
            <h3>外观主题</h3>
            <p>跟随企业统一的中性灰白视觉规范</p>
          </div>
        </div>

        <div class="theme-options">
          <button
            v-for="item in THEMES"
            :key="item.key"
            class="theme-card"
            :class="{ 'is-active': theme.mode === item.key }"
            type="button"
            @click="theme.setMode(item.key)"
          >
            <span class="theme-preview" :class="`is-${item.key}`">
              <span class="theme-preview__side" />
              <span class="theme-preview__body">
                <span class="theme-preview__bar" />
                <span class="theme-preview__line" />
                <span class="theme-preview__line is-short" />
              </span>
            </span>
            <span class="theme-card__foot">
              <span>
                <strong>{{ item.label }}</strong>
                <small>{{ item.desc }}</small>
              </span>
              <span class="theme-card__check" :class="{ 'is-on': theme.mode === item.key }">
                <AppIcon v-if="theme.mode === item.key" name="check" :size="12" :stroke-width="2.6" />
              </span>
            </span>
          </button>
        </div>

        <div class="theme-tip">
          <AppIcon :name="theme.mode === 'dark' ? 'moon' : 'sun'" :size="14" />
          {{ theme.mode === 'dark' ? '深色模式已启用，适合夜间值守监控' : '浅色模式已启用，适合日常运营办公' }}
        </div>
      </article>
    </section>

    <section class="grid grid--2">
      <article class="card panel">
        <div class="panel__head">
          <div>
            <h3>通知设置</h3>
            <p>风险与合规提醒将通过站内信推送</p>
          </div>
        </div>

        <ul class="setting-list">
          <li v-for="item in NOTIFY_ITEMS" :key="item.key">
            <div class="setting-list__body">
              <strong>{{ item.label }}</strong>
              <span>{{ item.desc }}</span>
            </div>
            <button
              class="switch"
              :class="{ 'is-on': prefs[item.key] }"
              type="button"
              :aria-pressed="prefs[item.key]"
              :aria-label="item.label"
              @click="prefs[item.key] = !prefs[item.key]"
            />
          </li>
        </ul>
      </article>

      <article class="card panel">
        <div class="panel__head">
          <div>
            <h3>存证网络</h3>
            <p>长安链 · 产品溯源存证节点状态</p>
          </div>
          <StatusTag text="运行正常" tone="brand" dot />
        </div>

        <ul class="network-list">
          <li v-for="item in NETWORK" :key="item.label">
            <span>{{ item.label }}</span>
            <strong :class="{ mono: item.mono }">{{ item.value }}</strong>
          </li>
        </ul>

        <div class="network-actions">
          <button class="btn btn--sm" type="button" @click="checkNetwork">
            <AppIcon name="refresh" :size="13" />
            重新检测
          </button>
          <span>上次检测：2026-11-02 10:42</span>
        </div>
      </article>
    </section>

    <section class="grid grid--2-1">
      <article class="card panel">
        <div class="panel__head">
          <div>
            <h3>角色与权限</h3>
            <p>按职责分配最小可用权限</p>
          </div>
          <span class="tag tag--line">4 个角色</span>
        </div>

        <div class="table-wrap">
          <table class="table">
            <thead>
              <tr>
                <th>角色</th>
                <th>成员数</th>
                <th>数据权限</th>
                <th>操作权限</th>
                <th>状态</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="role in ROLES" :key="role.name">
                <td class="cell-strong">{{ role.name }}</td>
                <td class="cell-sub">{{ role.members }} 人</td>
                <td>
                  <div class="role-tags">
                    <span v-for="tag in role.data" :key="tag" class="tag tag--line">{{ tag }}</span>
                  </div>
                </td>
                <td class="cell-sub">{{ role.actions }}</td>
                <td><StatusTag text="启用中" tone="brand" dot /></td>
              </tr>
            </tbody>
          </table>
        </div>
      </article>

      <article class="card panel">
        <div class="panel__head">
          <div>
            <h3>数据导出</h3>
            <p>导出当前平台模拟数据用于核对</p>
          </div>
        </div>

        <div class="export-list">
          <button class="export-item" type="button" @click="exportCodes">
            <span class="export-item__icon"><AppIcon name="qrcode" :size="16" /></span>
            <span class="export-item__body">
              <strong>溯源码清单</strong>
              <small>{{ codes.length }} 条码记录</small>
            </span>
            <AppIcon name="download" :size="14" />
          </button>
          <button class="export-item" type="button" @click="exportBatches">
            <span class="export-item__icon"><AppIcon name="box" :size="16" /></span>
            <span class="export-item__body">
              <strong>批次清单</strong>
              <small>{{ BATCHES.length }} 个生产批次</small>
            </span>
            <AppIcon name="download" :size="14" />
          </button>
          <button class="export-item" type="button" @click="exportCerts">
            <span class="export-item__icon"><AppIcon name="file" :size="16" /></span>
            <span class="export-item__body">
              <strong>凭证清单</strong>
              <small>{{ CERTS.length }} 张有效凭证</small>
            </span>
            <AppIcon name="download" :size="14" />
          </button>
        </div>

        <div class="about">
          <div>
            <span>移动端</span>
            <strong>uni-app · Vue3</strong>
          </div>
          <div>
            <span>管理端</span>
            <strong>Vue3 · TypeScript</strong>
          </div>
          <div>
            <span>存证网络</span>
            <strong>长安链</strong>
          </div>
        </div>
      </article>
    </section>
  </div>
</template>

<script setup lang="ts">
import { reactive } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import AppIcon from '@/components/AppIcon.vue'
import StatusTag from '@/components/StatusTag.vue'
import { useThemeStore } from '@/stores/theme'
import { useToast } from '@/composables/useToast'
import { BATCHES, CERTS, INITIAL_CODES } from '@/mock/data'
import { BATCH_STATUS_TEXT, CERT_STATUS_TEXT, CODE_STATUS_TEXT } from '@/constants/stages'
import { downloadCsv } from '@/utils/format'

const theme = useThemeStore()
const { push } = useToast()

const THEMES = [
  { key: 'light', label: '浅色模式', desc: '默认 · 适合日间办公' },
  { key: 'dark', label: '深色模式', desc: '低亮度 · 适合夜间值守' },
] as const

const NOTIFY_ITEMS = [
  { key: 'risk', label: '风险扫码预警', desc: '异地高频、未激活查询等异常即时推送' },
  { key: 'expire', label: '凭证到期提醒', desc: '提前 30 天提醒运营与质检人员' },
  { key: 'weekly', label: '运营周报摘要', desc: '每周一 09:00 推送扫码与批次概览' },
  { key: 'audit', label: '新主体接入审核', desc: '有新的原料或零售主体提交接入时提醒' },
] as const

const NETWORK = [
  { label: '存证网络', value: '长安链 · 溯源存证', mono: false },
  { label: '共识节点', value: '12 / 12 在线', mono: false },
  { label: '区块高度', value: '29,118,640', mono: true },
  { label: '平均确认耗时', value: '1.8 s', mono: true },
  { label: '今日存证笔数', value: '18,420', mono: true },
]

const ROLES = [
  {
    name: '超级管理员',
    members: 2,
    data: ['全平台数据', '存证记录'],
    actions: '全部功能',
  },
  {
    name: '质检专员',
    members: 6,
    data: ['批次质检', '凭证管理'],
    actions: '凭证审核、批次复核',
  },
  {
    name: '运营专员',
    members: 12,
    data: ['批次管理', '码管理', '分析看板'],
    actions: '赋码、导出、预警处理',
  },
  {
    name: '门店账号',
    members: 368,
    data: ['本门店批次'],
    actions: '扫码核验、到店验收',
  },
]

const platform = reactive({
  name: '链控 · 全链路溯源平台',
  company: '链控数字科技有限公司',
  hotline: '400-800-1288',
  email: 'trace@liankong.cn',
  retention: '10',
  timezone: 'Asia/Shanghai',
})

const prefs = reactive({
  risk: true,
  expire: true,
  weekly: false,
  audit: true,
})

const codes = INITIAL_CODES

function savePlatform() {
  push('平台信息已保存')
}

function checkNetwork() {
  push('存证网络检测完成，12 个节点全部正常')
}

function exportCodes() {
  downloadCsv(
    '链控-溯源码清单.csv',
    ['溯源码', '关联商品', '批次号', '状态', '扫码次数', '生成时间'],
    codes.map((item) => [
      item.code,
      item.productName,
      item.batchNo,
      CODE_STATUS_TEXT[item.status],
      item.scans,
      item.createdAt,
    ])
  )
  push('溯源码清单已导出')
}

function exportBatches() {
  downloadCsv(
    '链控-批次清单.csv',
    ['批次号', '商品名称', '品类', '生产日期', '有效期至', '状态'],
    BATCHES.map((item) => [
      item.batchNo,
      item.productName,
      item.category,
      item.productionDate,
      item.expiryDate,
      BATCH_STATUS_TEXT[item.status],
    ])
  )
  push('批次清单已导出')
}

function exportCerts() {
  downloadCsv(
    '链控-凭证清单.csv',
    ['凭证名称', '签发机构', '证书编号', '关联主体', '有效期至', '状态'],
    CERTS.map((item) => [
      item.name,
      item.issuer,
      item.no,
      item.entity,
      item.expiresAt,
      CERT_STATUS_TEXT[item.status],
    ])
  )
  push('凭证清单已导出')
}
</script>

<style scoped>
.form-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-top: 18px;
  padding-top: 16px;
  border-top: 1px solid var(--line);
}

.form-foot span {
  color: var(--ink-3);
  font-size: 11px;
}

/* 主题 */
.theme-options {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.theme-card {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 10px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface);
  text-align: left;
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

.theme-card:hover {
  border-color: var(--brand-2);
}

.theme-card.is-active {
  border-color: var(--brand);
  box-shadow: 0 0 0 2px var(--brand-soft);
}

.theme-preview {
  display: flex;
  height: 62px;
  overflow: hidden;
  border: 1px solid var(--line);
  border-radius: 8px;
}

.theme-preview.is-light {
  background: #f3f4f6;
}

.theme-preview.is-dark {
  background: #0d1014;
  border-color: rgba(255, 255, 255, 0.08);
}

.theme-preview__side {
  width: 21%;
  background: #ffffff;
}

.theme-preview.is-dark .theme-preview__side {
  background: #151a20;
}

.theme-preview__body {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: 5px;
  padding: 9px;
}

.theme-preview__bar {
  height: 7px;
  width: 52%;
  border-radius: 3px;
  background: #0f6b57;
}

.theme-preview__line {
  height: 5px;
  width: 78%;
  border-radius: 2px;
  background: #e7eaee;
}

.theme-preview.is-dark .theme-preview__line {
  background: #2a323c;
}

.theme-preview__line.is-short {
  width: 56%;
}

.theme-card__foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.theme-card__foot > span:first-child {
  display: flex;
  flex-direction: column;
  gap: 1px;
}

.theme-card__foot strong {
  color: var(--ink);
  font-size: 12.5px;
  font-weight: 600;
}

.theme-card__foot small {
  color: var(--ink-3);
  font-size: 10.5px;
}

.theme-card__check {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 18px;
  height: 18px;
  flex-shrink: 0;
  border: 1px solid var(--line-2);
  border-radius: 50%;
  color: #ffffff;
}

.theme-card__check.is-on {
  border-color: var(--brand);
  background: var(--brand);
}

.theme-tip {
  display: flex;
  align-items: center;
  gap: 7px;
  margin-top: 14px;
  padding: 9px 10px;
  border-radius: 8px;
  background: var(--surface-2);
  color: var(--ink-3);
  font-size: 10.5px;
}

/* 设置列表 */
.setting-list {
  display: flex;
  flex-direction: column;
}

.setting-list li {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 13px 0;
  border-bottom: 1px solid var(--line);
}

.setting-list li:last-child {
  border-bottom: none;
}

.setting-list__body {
  display: flex;
  flex-direction: column;
  gap: 2px;
  flex: 1;
}

.setting-list__body strong {
  color: var(--ink);
  font-size: 12.5px;
  font-weight: 600;
}

.setting-list__body span {
  color: var(--ink-3);
  font-size: 11px;
}

/* 网络 */
.network-list {
  display: flex;
  flex-direction: column;
}

.network-list li {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 9px 0;
  border-bottom: 1px dashed var(--line);
  font-size: 12px;
}

.network-list li:last-child {
  border-bottom: none;
}

.network-list span {
  color: var(--ink-3);
}

.network-list strong {
  color: var(--ink-2);
  font-size: 12px;
  font-weight: 500;
}

.network-actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px solid var(--line);
}

.network-actions span {
  color: var(--ink-3);
  font-size: 10.5px;
}

.role-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

/* 导出 */
.export-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.export-item {
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 11px 12px;
  border: 1px solid var(--line);
  border-radius: 9px;
  background: var(--surface);
  text-align: left;
  transition: border-color 0.15s ease, background 0.15s ease;
}

.export-item:hover {
  border-color: var(--brand);
  background: var(--surface-2);
}

.export-item__icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 30px;
  height: 30px;
  flex-shrink: 0;
  border-radius: 8px;
  background: var(--brand-soft);
  color: var(--brand);
}

.export-item__body {
  display: flex;
  flex-direction: column;
  gap: 1px;
  flex: 1;
}

.export-item__body strong {
  color: var(--ink);
  font-size: 12px;
  font-weight: 600;
}

.export-item__body small {
  color: var(--ink-3);
  font-size: 10.5px;
}

.export-item > .app-icon {
  color: var(--ink-3);
}

.about {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
  margin-top: 16px;
  padding-top: 14px;
  border-top: 1px solid var(--line);
}

.about > div {
  display: flex;
  flex-direction: column;
  gap: 1px;
}

.about span {
  color: var(--ink-3);
  font-size: 10px;
}

.about strong {
  color: var(--ink-2);
  font-size: 10.5px;
  font-weight: 500;
}

@media (max-width: 720px) {
  .form-foot {
    flex-direction: column;
    align-items: flex-start;
  }

  .about {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
