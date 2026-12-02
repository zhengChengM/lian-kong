<template>
  <div class="admin">
    <aside class="sidebar">
      <RouterLink to="/dashboard" class="brand">
        <span class="brand__mark">链</span>
        <span class="brand__text">
          <strong>链控</strong>
          <small>全链路溯源管理台</small>
        </span>
      </RouterLink>

      <nav class="nav">
        <div v-for="group in NAV_GROUPS" :key="group.label" class="nav__group">
          <div class="nav__label">{{ group.label }}</div>
          <RouterLink
            v-for="item in group.items"
            :key="item.path"
            :to="item.path"
            class="nav__item"
            :class="{ 'is-active': route.path === item.path }"
            :title="item.label"
          >
            <AppIcon :name="item.icon" :size="17" />
            <span class="nav__text">{{ item.label }}</span>
            <span v-if="item.badge" class="nav__badge">{{ item.badge }}</span>
          </RouterLink>
        </div>
      </nav>

      <div class="sidebar__foot">
        <div class="chain-card">
          <div class="chain-card__head">
            <span class="chain-card__dot" />
            <span>长安链 · 存证中</span>
          </div>
          <div class="chain-card__row">
            <span>区块高度</span>
            <strong class="mono">29,118,640</strong>
          </div>
          <div class="chain-card__row">
            <span>今日存证</span>
            <strong class="mono">18,420</strong>
          </div>
        </div>
        <div class="sidebar__version">v0.1.0 · PC 管理端</div>
      </div>
    </aside>

    <div class="main">
      <header class="topbar">
        <div class="crumb">
          <span class="crumb__root">链控平台</span>
          <AppIcon name="chevron-right" :size="12" />
          <strong>{{ pageTitle }}</strong>
        </div>

        <div class="topbar__right">
          <form class="quick-search" @submit.prevent="quickSearch">
            <AppIcon name="search" :size="15" />
            <input v-model="keyword" placeholder="输入溯源码快速查询" aria-label="溯源码快速查询" />
            <kbd>Enter</kbd>
          </form>

          <button
            class="icon-btn"
            type="button"
            :title="theme.mode === 'dark' ? '切换到浅色模式' : '切换到深色模式'"
            @click="theme.toggle()"
          >
            <AppIcon :name="theme.mode === 'dark' ? 'sun' : 'moon'" :size="17" />
          </button>

          <button ref="notifRef" class="icon-btn" type="button" title="风险通知" @click="toggleNotif">
            <AppIcon name="bell" :size="17" />
            <span v-if="unread" class="notif-dot" />
          </button>

          <span class="topbar__divider" />

          <div class="user">
            <span class="user__avatar">运</span>
            <span class="user__meta">
              <strong>运营中心</strong>
              <small>平台管理员</small>
            </span>
          </div>
        </div>

        <Transition name="fade">
          <div v-if="notifOpen" class="notif-panel">
            <div class="notif-panel__head">
              <strong>风险通知</strong>
              <button class="text-link" type="button" @click="readAll">全部已读</button>
            </div>
            <RouterLink
              v-for="alert in alerts"
              :key="alert.id"
              to="/analytics"
              class="notif-item"
              @click="notifOpen = false"
            >
              <span class="notif-item__icon" :class="`is-${alert.level}`">
                <AppIcon name="alert" :size="14" />
              </span>
              <span class="notif-item__body">
                <strong>{{ alert.title }}</strong>
                <small>{{ alert.desc }}</small>
                <em>{{ alert.time }}</em>
              </span>
            </RouterLink>
            <div class="notif-panel__foot">
              <RouterLink to="/analytics" class="text-link" @click="notifOpen = false">
                查看全部异常明细
                <AppIcon name="arrow-right" :size="12" />
              </RouterLink>
            </div>
          </div>
        </Transition>
      </header>

      <main class="content">
        <RouterView />
      </main>

      <footer class="foot">
        <span>链控 · 产品全链路可信溯源平台</span>
        <span>数据由生产、物流与零售终端共同上链</span>
      </footer>
    </div>

    <ToastHost />
  </div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watchEffect } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AppIcon from '@/components/AppIcon.vue'
import ToastHost from '@/components/ToastHost.vue'
import { useThemeStore } from '@/stores/theme'
import { useToast } from '@/composables/useToast'
import { ALERTS } from '@/mock/data'

const NAV_GROUPS = [
  {
    label: '运营总览',
    items: [{ path: '/dashboard', label: '数据看板', icon: 'dashboard' }],
  },
  {
    label: '溯源管理',
    items: [
      { path: '/trace', label: '溯源查询', icon: 'search' },
      { path: '/batches', label: '批次管理', icon: 'box', badge: '2' },
      { path: '/codes', label: '溯源码管理', icon: 'qrcode' },
    ],
  },
  {
    label: '主体与凭证',
    items: [
      { path: '/entities', label: '主体管理', icon: 'building' },
      { path: '/certs', label: '凭证管理', icon: 'file', badge: '3' },
    ],
  },
  {
    label: '数据分析',
    items: [{ path: '/analytics', label: '扫码分析', icon: 'chart' }],
  },
  {
    label: '平台',
    items: [{ path: '/settings', label: '系统设置', icon: 'settings' }],
  },
]

const route = useRoute()
const router = useRouter()
const theme = useThemeStore()
const { push } = useToast()

const keyword = ref('')
const notifOpen = ref(false)
const unread = ref(true)
const notifRef = ref<HTMLElement | null>(null)
const alerts = ALERTS.slice(0, 3)

const pageTitle = computed(() => (route.meta.title as string) || '数据看板')

watchEffect(() => {
  document.title = `${pageTitle.value} · 链控管理台`
})

function quickSearch() {
  const value = keyword.value.trim()
  if (value.length < 4) {
    push('请输入完整的溯源码', 'error')
    return
  }
  router.push({ path: '/trace', query: { code: value.toUpperCase() } })
  keyword.value = ''
}

function toggleNotif() {
  notifOpen.value = !notifOpen.value
}

function readAll() {
  unread.value = false
  notifOpen.value = false
  push('风险通知已全部标记为已读')
}

function onDocumentClick(event: MouseEvent) {
  if (!notifOpen.value) return
  const target = event.target as HTMLElement
  if (notifRef.value && !notifRef.value.contains(target) && !target.closest('.notif-panel')) {
    notifOpen.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', onDocumentClick)
})

onBeforeUnmount(() => {
  document.removeEventListener('click', onDocumentClick)
})
</script>

<style scoped>
.admin {
  display: flex;
  min-height: 100vh;
  background: var(--bg);
}

/* ============================ 侧边栏 ============================ */

.sidebar {
  position: fixed;
  top: 0;
  bottom: 0;
  left: 0;
  z-index: 40;
  display: flex;
  flex-direction: column;
  width: var(--sidebar-w);
  border-right: 1px solid var(--line);
  background: var(--surface);
}

.brand {
  display: flex;
  align-items: center;
  gap: 11px;
  height: var(--topbar-h);
  flex-shrink: 0;
  padding: 0 18px;
  border-bottom: 1px solid var(--line);
}

.brand__mark {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  flex-shrink: 0;
  border-radius: 10px;
  background: linear-gradient(145deg, var(--brand-2), var(--brand));
  color: #ffffff;
  font-size: 16px;
  font-weight: 700;
  box-shadow: 0 4px 10px color-mix(in srgb, var(--brand) 24%, transparent);
}

.brand__text {
  display: flex;
  flex-direction: column;
  line-height: 1.3;
  min-width: 0;
}

.brand__text strong {
  color: var(--ink);
  font-size: 15px;
  letter-spacing: 1px;
}

.brand__text small {
  color: var(--ink-3);
  font-size: 10px;
  letter-spacing: 0.4px;
  white-space: nowrap;
}

.nav {
  flex: 1;
  overflow-y: auto;
  padding: 14px 12px;
}

.nav__group + .nav__group {
  margin-top: 16px;
}

.nav__label {
  padding: 0 10px 6px;
  color: var(--ink-3);
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 1.4px;
}

.nav__item {
  position: relative;
  display: flex;
  align-items: center;
  gap: 10px;
  height: 38px;
  margin-bottom: 2px;
  padding: 0 10px;
  border-radius: 9px;
  color: var(--ink-2);
  font-size: 13px;
  transition: background 0.15s ease, color 0.15s ease;
}

.nav__item:hover {
  background: var(--surface-2);
  color: var(--ink);
}

.nav__item.is-active {
  background: var(--brand-soft);
  color: var(--brand);
  font-weight: 600;
}

.nav__item.is-active::before {
  content: '';
  position: absolute;
  left: -12px;
  top: 9px;
  bottom: 9px;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--brand);
}

.nav__text {
  flex: 1;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.nav__badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 18px;
  height: 18px;
  padding: 0 5px;
  border-radius: 999px;
  background: var(--danger-soft);
  color: var(--danger);
  font-size: 10px;
  font-weight: 600;
}

.sidebar__foot {
  flex-shrink: 0;
  padding: 12px;
}

.chain-card {
  padding: 12px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface-2);
}

.chain-card__head {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 8px;
  color: var(--ink-2);
  font-size: 11px;
  font-weight: 600;
}

.chain-card__dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--brand-2);
  box-shadow: 0 0 0 3px var(--brand-soft);
}

.chain-card__row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 2px 0;
  color: var(--ink-3);
  font-size: 10.5px;
}

.chain-card__row strong {
  color: var(--ink-2);
  font-size: 11px;
  font-weight: 500;
}

.sidebar__version {
  padding-top: 10px;
  color: var(--ink-3);
  font-size: 10px;
  text-align: center;
  opacity: 0.8;
}

/* ============================ 主区域 ============================ */

.main {
  display: flex;
  flex: 1;
  flex-direction: column;
  min-width: 0;
  margin-left: var(--sidebar-w);
}

.topbar {
  position: sticky;
  top: 0;
  z-index: 30;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  height: var(--topbar-h);
  padding: 0 26px;
  border-bottom: 1px solid var(--line);
  background: color-mix(in srgb, var(--surface) 88%, transparent);
  backdrop-filter: blur(14px);
}

.crumb {
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 0;
  color: var(--ink-3);
  font-size: 12.5px;
  white-space: nowrap;
}

.crumb__root {
  color: var(--ink-3);
}

.crumb strong {
  overflow: hidden;
  color: var(--ink);
  font-weight: 600;
  text-overflow: ellipsis;
}

.topbar__right {
  position: relative;
  display: flex;
  align-items: center;
  gap: 6px;
}

.quick-search {
  display: flex;
  align-items: center;
  gap: 7px;
  width: 250px;
  height: 34px;
  margin-right: 6px;
  padding: 0 10px;
  border: 1px solid var(--line);
  border-radius: 9px;
  background: var(--surface-2);
  color: var(--ink-3);
  transition: border-color 0.15s ease, background 0.15s ease;
}

.quick-search:focus-within {
  border-color: var(--brand);
  background: var(--surface);
}

.quick-search input {
  width: 100%;
  min-width: 0;
  border: 0;
  outline: 0;
  background: transparent;
  color: var(--ink);
  font-size: 12.5px;
}

.quick-search input::placeholder {
  color: var(--ink-3);
}

.quick-search kbd {
  flex-shrink: 0;
  padding: 1px 5px;
  border: 1px solid var(--line-2);
  border-radius: 4px;
  color: var(--ink-3);
  font-family: inherit;
  font-size: 9.5px;
}

.notif-dot {
  position: absolute;
  top: 7px;
  right: 7px;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--danger);
  box-shadow: 0 0 0 2px var(--surface);
}

.topbar__divider {
  width: 1px;
  height: 22px;
  margin: 0 6px;
  background: var(--line);
}

.user {
  display: flex;
  align-items: center;
  gap: 9px;
  padding-left: 2px;
}

.user__avatar {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: var(--surface-3);
  color: var(--ink-2);
  font-size: 12px;
  font-weight: 600;
}

.user__meta {
  display: flex;
  flex-direction: column;
  line-height: 1.3;
}

.user__meta strong {
  color: var(--ink);
  font-size: 12px;
  font-weight: 600;
}

.user__meta small {
  color: var(--ink-3);
  font-size: 10px;
}

.notif-panel {
  position: absolute;
  top: 56px;
  right: 78px;
  z-index: 60;
  width: 340px;
  overflow: hidden;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface);
  box-shadow: var(--shadow-lg);
}

.notif-panel__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 13px 15px 11px;
  border-bottom: 1px solid var(--line);
}

.notif-panel__head strong {
  font-size: 13px;
}

.notif-item {
  display: flex;
  gap: 10px;
  padding: 12px 15px;
  border-bottom: 1px solid var(--line);
  transition: background 0.15s ease;
}

.notif-item:hover {
  background: var(--surface-2);
}

.notif-item__icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  flex-shrink: 0;
  border-radius: 8px;
  background: var(--warn-soft);
  color: var(--warn);
}

.notif-item__icon.is-high {
  background: var(--danger-soft);
  color: var(--danger);
}

.notif-item__icon.is-low {
  background: var(--surface-3);
  color: var(--ink-3);
}

.notif-item__body {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.notif-item__body strong {
  color: var(--ink);
  font-size: 12.5px;
  font-weight: 600;
}

.notif-item__body small {
  display: -webkit-box;
  overflow: hidden;
  color: var(--ink-3);
  font-size: 11.5px;
  line-height: 1.5;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

.notif-item__body em {
  margin-top: 2px;
  color: var(--ink-3);
  font-size: 10.5px;
  font-style: normal;
  opacity: 0.85;
}

.notif-panel__foot {
  display: flex;
  justify-content: center;
  padding: 10px;
  background: var(--surface-2);
}

/* ============================ 内容区 ============================ */

.content {
  flex: 1;
  width: 100%;
  max-width: 1560px;
  margin: 0 auto;
  padding: 22px 26px;
}

.foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  max-width: 1560px;
  width: 100%;
  margin: 0 auto;
  padding: 16px 26px 22px;
  color: var(--ink-3);
  font-size: 11px;
  opacity: 0.85;
}

/* ============================ 响应式 ============================ */

@media (max-width: 1180px) {
  .quick-search {
    display: none;
  }
}

@media (max-width: 1024px) {
  .sidebar {
    width: 76px;
  }

  .main {
    margin-left: 76px;
  }

  .brand {
    justify-content: center;
    padding: 0;
  }

  .brand__text,
  .nav__label,
  .nav__text,
  .nav__badge,
  .chain-card__head span:last-child,
  .chain-card__row,
  .sidebar__version {
    display: none;
  }

  .nav {
    padding: 14px 10px;
  }

  .nav__group + .nav__group {
    margin-top: 10px;
    padding-top: 10px;
    border-top: 1px solid var(--line);
  }

  .nav__item {
    justify-content: center;
    height: 42px;
    padding: 0;
  }

  .nav__item.is-active::before {
    left: -10px;
  }

  .chain-card {
    display: flex;
    justify-content: center;
    padding: 10px 0;
  }

  .notif-panel {
    right: 18px;
  }
}

@media (max-width: 760px) {
  .topbar {
    padding: 0 16px;
  }

  .content {
    padding: 16px;
  }

  .foot {
    padding: 12px 16px 20px;
  }

  .user__meta {
    display: none;
  }

  .topbar__divider {
    display: none;
  }

  .crumb__root,
  .crumb .app-icon {
    display: none;
  }
}
</style>
