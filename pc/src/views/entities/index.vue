<template>
  <div class="page">
    <PageHeader title="主体管理" desc="管理原料、生产、流通与零售各环节的接入主体及工商核验状态">
      <template #actions>
        <button class="btn btn--ghost" type="button" @click="refresh">
          <AppIcon name="refresh" :size="15" />
          刷新
        </button>
        <button class="btn btn--primary" type="button" @click="exportEntities">
          <AppIcon name="download" :size="15" />
          导出主体
        </button>
      </template>
    </PageHeader>

    <section class="mini-kpis">
      <div v-for="item in kpis" :key="item.label" class="card mini-kpi">
        <span class="mini-kpi__label">{{ item.label }}</span>
        <div class="mini-kpi__value">{{ item.value }}<small>{{ item.unit }}</small></div>
        <span class="mini-kpi__hint">{{ item.hint }}</span>
      </div>
    </section>

    <section class="card panel">
      <div class="filters">
        <div class="field filters__search">
          <AppIcon name="search" :size="15" />
          <input v-model="keyword" placeholder="搜索主体名称 / 信用代码" />
        </div>
        <select v-model="role" class="control">
          <option value="">全部链路角色</option>
          <option v-for="item in ROLES" :key="item" :value="item">{{ item }}</option>
        </select>
        <span class="filters__count">共 {{ filtered.length }} 家主体</span>
      </div>

      <div class="table-wrap">
        <table class="table">
          <thead>
            <tr>
              <th>主体名称</th>
              <th>链路角色</th>
              <th>统一社会信用代码</th>
              <th>所在地</th>
              <th>联系人</th>
              <th class="num">关联商品</th>
              <th>核验状态</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in paged" :key="item.id">
              <td>
                <div class="entity-cell">
                  <span class="entity-cell__avatar">{{ item.name.slice(0, 1) }}</span>
                  <div class="entity-cell__body">
                    <div class="cell-strong ellipsis">{{ item.name }}</div>
                    <div class="cell-sub">接入于 {{ item.joinedAt }}</div>
                  </div>
                </div>
              </td>
              <td>
                <StatusTag :text="item.role" tone="brand" />
              </td>
              <td class="mono cell-sub">{{ item.creditCode }}</td>
              <td class="cell-sub address-cell ellipsis">{{ item.address }}</td>
              <td>
                <div class="cell-sub">{{ item.contact }}</div>
                <div class="cell-sub">{{ item.phone }}</div>
              </td>
              <td class="num cell-sub">{{ item.productCount }}</td>
              <td>
                <StatusTag v-if="item.verified" text="已核验" tone="brand" dot />
                <StatusTag v-else text="待核验" tone="warn" dot />
              </td>
              <td>
                <div class="cell-actions">
                  <button class="text-link" type="button" @click="openDetail(item)">查看详情</button>
                  <button class="text-link" type="button" @click="copyText(item.creditCode)">
                    复制代码
                  </button>
                </div>
              </td>
            </tr>
            <tr v-if="!paged.length">
              <td colspan="8">
                <div class="empty-hint">没有符合条件的主体</div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="totalPages > 1" class="pager">
        <span class="pager__info">第 {{ page }} / {{ totalPages }} 页</span>
        <div class="pager__buttons">
          <button class="btn btn--sm" type="button" :disabled="page === 1" @click="page -= 1">上一页</button>
          <button
            v-for="item in totalPages"
            :key="item"
            class="pager__num"
            :class="{ 'is-active': item === page }"
            type="button"
            @click="page = item"
          >
            {{ item }}
          </button>
          <button class="btn btn--sm" type="button" :disabled="page === totalPages" @click="page += 1">
            下一页
          </button>
        </div>
      </div>
    </section>

    <ModalDialog
      v-model="detailOpen"
      :title="selected?.name || '主体详情'"
      :subtitle="selected ? `${selected.role} · ${STAGE_MAP[selected.stage]?.name}` : ''"
      width="600px"
    >
      <template v-if="selected">
        <div class="detail-head">
          <StatusTag :text="selected.role" tone="brand" />
          <StatusTag v-if="selected.verified" text="工商已核验" tone="brand" dot />
          <StatusTag v-else text="待核验" tone="warn" dot />
          <span class="detail-head__joined">接入于 {{ selected.joinedAt }}</span>
        </div>

        <dl class="kv">
          <div>
            <dt>统一社会信用代码</dt>
            <dd class="mono">{{ selected.creditCode }}</dd>
          </div>
          <div>
            <dt>注册地址</dt>
            <dd>{{ selected.address }}</dd>
          </div>
          <div>
            <dt>联系人</dt>
            <dd>{{ selected.contact }}</dd>
          </div>
          <div>
            <dt>联系电话</dt>
            <dd>{{ selected.phone }}</dd>
          </div>
          <div>
            <dt>关联商品</dt>
            <dd>{{ selected.productCount }} 个商品</dd>
          </div>
        </dl>

        <div class="detail-tags">
          <span class="detail-tags__label">主体标签</span>
          <span v-for="tag in selected.tags" :key="tag" class="tag">{{ tag }}</span>
        </div>

        <div class="detail-products">
          <span class="detail-tags__label">关联商品</span>
          <div v-if="relatedProducts.length" class="detail-products__list">
            <button
              v-for="item in relatedProducts"
              :key="item.traceCode"
              class="related-product"
              type="button"
              @click="openTrace(item.traceCode)"
            >
              <img :src="item.thumb" :alt="item.name" />
              <span>
                <strong>{{ item.name }}</strong>
                <em class="mono">{{ item.traceCode }}</em>
              </span>
              <AppIcon name="chevron-right" :size="13" />
            </button>
          </div>
          <p v-else class="detail-empty">
            该主体暂未关联展示商品，平台累计关联 {{ selected.productCount }} 个商品批次。
          </p>
        </div>
      </template>

      <template #footer>
        <button class="btn" type="button" @click="detailOpen = false">关闭</button>
        <button v-if="selected" class="btn btn--primary" type="button" @click="copyText(selected.creditCode)">
          <AppIcon name="copy" :size="14" />
          复制信用代码
        </button>
      </template>
    </ModalDialog>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import PageHeader from '@/components/PageHeader.vue'
import AppIcon from '@/components/AppIcon.vue'
import StatusTag from '@/components/StatusTag.vue'
import ModalDialog from '@/components/ModalDialog.vue'
import { ENTITIES, TRACE_PRODUCTS } from '@/mock/data'
import { STAGE_MAP } from '@/constants/stages'
import { useToast } from '@/composables/useToast'
import { downloadCsv } from '@/utils/format'
import type { Entity } from '@/types'

const router = useRouter()
const { push } = useToast()

const ROLES = ['原料主体', '供应渠道', '生产厂家', '销售渠道', '零售终端'] as const

const keyword = ref('')
const role = ref('')
const page = ref(1)
const pageSize = 10
const detailOpen = ref(false)
const selected = ref<Entity | null>(null)

const filtered = computed(() => {
  const key = keyword.value.trim().toLowerCase()
  return ENTITIES.filter((item) => {
    const matchKey =
      !key ||
      item.name.toLowerCase().includes(key) ||
      item.creditCode.toLowerCase().includes(key)
    const matchRole = !role.value || item.role === role.value
    return matchKey && matchRole
  })
})

const totalPages = computed(() => Math.max(1, Math.ceil(filtered.value.length / pageSize)))
const paged = computed(() => filtered.value.slice((page.value - 1) * pageSize, page.value * pageSize))

const kpis = computed(() => [
  { label: '接入主体', value: 12860, unit: '家', hint: '覆盖 31 个省级行政区' },
  { label: '已核验', value: 12418, unit: '家', hint: '核验率 96.6%' },
  { label: '待核验', value: 442, unit: '家', hint: '工商信息核验中' },
  { label: '本月新增', value: 128, unit: '家', hint: '环比 +8.4%' },
])

const relatedProducts = computed(() => {
  if (!selected.value) return []
  return TRACE_PRODUCTS.filter((product) =>
    product.companies.some((company) => company.name === selected.value?.name)
  )
})

watch([keyword, role], () => {
  page.value = 1
})

watch(totalPages, (value) => {
  if (page.value > value) page.value = value
})

function openDetail(entity: Entity) {
  selected.value = entity
  detailOpen.value = true
}

function openTrace(code: string) {
  detailOpen.value = false
  router.push({ path: '/trace', query: { code } })
}

async function copyText(text: string) {
  try {
    await navigator.clipboard.writeText(text)
  } catch {
    const area = document.createElement('textarea')
    area.value = text
    area.style.position = 'fixed'
    area.style.opacity = '0'
    document.body.appendChild(area)
    area.select()
    document.execCommand('copy')
    document.body.removeChild(area)
  }
  push('统一社会信用代码已复制')
}

function exportEntities() {
  downloadCsv(
    '链控-主体清单.csv',
    ['主体名称', '链路角色', '统一社会信用代码', '注册地址', '联系人', '联系电话', '关联商品数', '核验状态', '接入时间'],
    filtered.value.map((item) => [
      item.name,
      item.role,
      item.creditCode,
      item.address,
      item.contact,
      item.phone,
      item.productCount,
      item.verified ? '已核验' : '待核验',
      item.joinedAt,
    ])
  )
  push('主体清单已导出')
}

function refresh() {
  push('主体数据已刷新')
}
</script>

<style scoped>
.mini-kpis {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}

.mini-kpi {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 14px 16px;
}

.mini-kpi__label {
  color: var(--ink-3);
  font-size: 11px;
}

.mini-kpi__value {
  color: var(--ink);
  font-size: 22px;
  font-weight: 700;
  line-height: 1.2;
  font-variant-numeric: tabular-nums;
}

.mini-kpi__value small {
  margin-left: 3px;
  color: var(--ink-3);
  font-size: 10px;
  font-weight: 400;
}

.mini-kpi__hint {
  color: var(--ink-3);
  font-size: 10.5px;
}

.filters {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.filters__search {
  width: 260px;
}

.filters__count {
  margin-left: auto;
  color: var(--ink-3);
  font-size: 11.5px;
}

.entity-cell {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 220px;
}

.entity-cell__avatar {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  flex-shrink: 0;
  border-radius: 9px;
  background: var(--brand-soft);
  color: var(--brand);
  font-size: 13px;
  font-weight: 600;
}

.entity-cell__body {
  min-width: 0;
}

.address-cell {
  max-width: 220px;
}

.pager {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 16px;
  padding-top: 14px;
  border-top: 1px solid var(--line);
}

.pager__info {
  color: var(--ink-3);
  font-size: 11.5px;
}

.pager__buttons {
  display: flex;
  align-items: center;
  gap: 4px;
}

.pager__num {
  width: 30px;
  height: 30px;
  border: 1px solid var(--line-2);
  border-radius: 8px;
  background: var(--surface);
  color: var(--ink-2);
  font-size: 12px;
}

.pager__num:hover {
  border-color: var(--brand);
  color: var(--brand);
}

.pager__num.is-active {
  border-color: var(--brand);
  background: var(--brand);
  color: #ffffff;
}

.detail-head {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.detail-head__joined {
  margin-left: auto;
  color: var(--ink-3);
  font-size: 11px;
}

.detail-tags {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 7px;
  margin-top: 16px;
  padding-top: 14px;
  border-top: 1px solid var(--line);
}

.detail-tags__label {
  color: var(--ink-3);
  font-size: 11px;
}

.detail-products {
  margin-top: 16px;
  padding-top: 14px;
  border-top: 1px solid var(--line);
}

.detail-products__list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: 8px;
}

.related-product {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 10px;
  border: 1px solid var(--line);
  border-radius: 9px;
  background: var(--surface-2);
  text-align: left;
  transition: border-color 0.15s ease, background 0.15s ease;
}

.related-product:hover {
  border-color: var(--brand);
  background: var(--surface);
}

.related-product img {
  width: 34px;
  height: 34px;
  flex-shrink: 0;
  border-radius: 7px;
  object-fit: cover;
  background: var(--surface-3);
}

.related-product span {
  display: flex;
  flex-direction: column;
  gap: 1px;
  flex: 1;
  min-width: 0;
}

.related-product strong {
  overflow: hidden;
  color: var(--ink);
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.related-product em {
  color: var(--ink-3);
  font-size: 10px;
  font-style: normal;
}

.related-product .app-icon {
  color: var(--ink-3);
}

.detail-empty {
  margin-top: 6px;
  color: var(--ink-3);
  font-size: 11.5px;
  line-height: 1.6;
}

@media (max-width: 1280px) {
  .mini-kpis {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 720px) {
  .mini-kpis {
    grid-template-columns: minmax(0, 1fr);
  }

  .filters__search {
    width: 100%;
  }
}
</style>
