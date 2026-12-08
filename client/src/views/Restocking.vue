<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
      <p class="filters-note">{{ t('restocking.filtersNote') }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else>
      <div class="card budget-card">
        <div class="budget-readout">{{ money(budget) }}</div>
        <input
          type="range"
          class="budget-slider"
          min="0"
          :max="sliderMax"
          step="100"
          :value="budget"
          :disabled="submitting"
          :aria-label="t('restocking.budget')"
          @input="onSliderInput"
        />
        <div class="budget-range">
          <span>{{ money(0) }}</span>
          <span>{{ money(sliderMax) }}</span>
        </div>
      </div>

      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.budget') }}</div>
          <div class="stat-value">{{ money(budget) }}</div>
        </div>
        <div class="stat-card info">
          <div class="stat-label">{{ t('restocking.recommendedTotal') }}</div>
          <div class="stat-value">{{ money(totalCost) }}</div>
        </div>
        <div class="stat-card success">
          <div class="stat-label">{{ t('restocking.remaining') }}</div>
          <div class="stat-value">{{ money(remainingBudget) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.items') }}</div>
          <div class="stat-value">{{ items.length }}</div>
        </div>
      </div>

      <div v-if="orderError" class="error">{{ orderError }}</div>
      <div v-if="refreshError" class="error">{{ refreshError }}</div>
      <div v-if="placedOrder" class="success-banner">
        <span>
          {{ t('restocking.orderPlaced', {
            number: placedOrder.order_number,
            total: money(placedOrder.total_cost),
            date: formatDate(placedOrder.expected_delivery)
          }) }}
        </span>
        <router-link to="/orders">{{ t('restocking.viewOrders') }}</router-link>
      </div>

      <div class="card">
        <div class="card-header table-header" :class="{ refreshing: refreshing }">
          <h3 class="card-title">{{ t('restocking.items') }} ({{ items.length }})</h3>
          <button
            type="button"
            class="place-order-btn"
            :disabled="items.length === 0 || submitting || refreshing || !!placedOrder"
            @click="placeOrder"
          >
            {{ submitting ? t('restocking.placing') : t('restocking.placeOrder') }}
          </button>
        </div>

        <div v-if="items.length === 0" class="empty-state">{{ t('restocking.noItems') }}</div>
        <div v-else class="table-container">
          <table>
            <thead>
              <tr>
                <th>{{ t('restocking.table.sku') }}</th>
                <th>{{ t('restocking.table.item') }}</th>
                <th>{{ t('restocking.table.trend') }}</th>
                <th class="num">{{ t('restocking.table.quantity') }}</th>
                <th class="num">{{ t('restocking.table.unitCost') }}</th>
                <th class="num">{{ t('restocking.table.lineTotal') }}</th>
                <th class="num">{{ t('restocking.table.leadTime') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in items" :key="item.sku">
                <td><strong>{{ item.sku }}</strong></td>
                <td>{{ translateProductName(item.name) }}</td>
                <td>
                  <span :class="['badge', item.trend]">{{ t(`trends.${item.trend}`) }}</span>
                </td>
                <td class="num">
                  <!-- Partial lines show "bought / forecasted" so the shortfall is visible -->
                  <template v-if="item.is_partial">
                    {{ item.quantity }} / {{ item.forecasted_demand }}
                    <span class="badge warning">{{ t('restocking.partial') }}</span>
                  </template>
                  <template v-else>{{ item.quantity }}</template>
                </td>
                <td class="num">{{ money(item.unit_cost, 2) }}</td>
                <td class="num"><strong>{{ money(item.line_total, 2) }}</strong></td>
                <td class="num">{{ item.lead_time_days }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { formatCurrency, formatCurrencyWithDecimals } from '../utils/currency'

const DEBOUNCE_MS = 250

export default {
  name: 'Restocking',
  setup() {
    const { t, currentCurrency, currentLocale, translateProductName } = useI18n()

    const loading = ref(true)
    const error = ref(null)
    // Inline error for slider-triggered refreshes; keeps the page and slider usable
    const refreshError = ref(null)
    const refreshing = ref(false)
    const budget = ref(0)
    const maxBudget = ref(0)
    const items = ref([])
    const totalCost = ref(0)
    const remainingBudget = ref(0)

    const submitting = ref(false)
    const orderError = ref(null)
    const placedOrder = ref(null)

    // Round max_budget up to the slider step so the top of the range is reachable
    // (the server accepts budgets above max_budget and simply buys everything)
    const sliderMax = computed(() => Math.ceil(maxBudget.value / 100) * 100)

    let debounceTimer = null
    // Monotonic id of the latest request; older responses are discarded
    let latestRequestId = 0

    // decimals = 0 uses the whole-unit formatter; JPY never shows decimals
    const money = (amount, decimals = 0) => {
      return decimals > 0
        ? formatCurrencyWithDecimals(amount, currentCurrency.value, decimals)
        : formatCurrency(amount, currentCurrency.value)
    }

    const formatDate = (dateString) => {
      const date = new Date(dateString)
      if (isNaN(date.getTime())) return ''
      return date.toLocaleDateString(currentLocale.value === 'ja' ? 'ja-JP' : 'en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      })
    }

    const loadRecommendations = async (value, isInitial = false) => {
      const requestId = ++latestRequestId
      refreshing.value = true
      try {
        const data = await api.getRestockRecommendations(value)
        // A newer request was issued while this one was in flight: drop the stale result
        if (requestId !== latestRequestId) return
        items.value = data.items
        totalCost.value = data.total_cost
        remainingBudget.value = data.remaining_budget
        refreshError.value = null
      } catch (err) {
        if (requestId !== latestRequestId) return
        // Rethrow for the initial load (handled by init -> page-level error);
        // slider refreshes only show an inline message
        if (isInitial) throw err
        refreshError.value = t('restocking.error') + ': ' + err.message
      } finally {
        if (requestId === latestRequestId) refreshing.value = false
      }
    }

    const onSliderInput = (event) => {
      budget.value = Number(event.target.value)
      // Disable Place Order immediately; the latest request's completion resets this
      refreshing.value = true
      // A placed-order banner refers to a previous budget; clear it on change
      placedOrder.value = null
      orderError.value = null
      clearTimeout(debounceTimer)
      debounceTimer = setTimeout(() => loadRecommendations(budget.value), DEBOUNCE_MS)
    }

    const init = async () => {
      try {
        loading.value = true
        // Budget 0 returns no items but reports max_budget (cost of restocking everything)
        const probe = await api.getRestockRecommendations(0)
        maxBudget.value = probe.max_budget
        // Default to 50% of max, rounded to the nearest 500 and kept within the slider range
        budget.value = Math.min(Math.round(probe.max_budget * 0.5 / 500) * 500, sliderMax.value)
        await loadRecommendations(budget.value, true)
      } catch (err) {
        error.value = t('restocking.error') + ': ' + err.message
      } finally {
        loading.value = false
      }
    }

    const placeOrder = async () => {
      if (submitting.value || items.value.length === 0) return
      submitting.value = true
      orderError.value = null
      placedOrder.value = null
      try {
        placedOrder.value = await api.placeRestockOrder(budget.value)
      } catch (err) {
        // Prefer the server's detail message (e.g. nothing fits the budget)
        orderError.value = err.response?.data?.detail || err.message
      } finally {
        submitting.value = false
      }
    }

    onMounted(init)
    onBeforeUnmount(() => clearTimeout(debounceTimer))

    return {
      t,
      loading,
      error,
      refreshError,
      refreshing,
      budget,
      maxBudget,
      sliderMax,
      items,
      totalCost,
      remainingBudget,
      submitting,
      orderError,
      placedOrder,
      money,
      formatDate,
      onSliderInput,
      placeOrder,
      translateProductName
    }
  }
}
</script>

<style scoped>
.filters-note {
  color: var(--color-text-subtle);
}

.budget-card {
  display: grid;
  gap: var(--space-2);
  margin-bottom: var(--section-gap);
}

.budget-readout {
  font-size: var(--text-2xl);
  font-weight: 600;
  letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums;
  color: var(--color-text);
}

.budget-slider {
  width: 100%;
  margin: var(--space-2) 0 0;
  accent-color: var(--color-accent);
  cursor: pointer;
}

.budget-slider:disabled {
  cursor: not-allowed;
  opacity: 0.5;
}

.budget-range {
  display: flex;
  justify-content: space-between;
  font-size: var(--text-xs);
  font-variant-numeric: tabular-nums;
  color: var(--color-text-muted);
}

.table-header.refreshing {
  opacity: 0.7;
}

/* Primary button */
.place-order-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: var(--control-h);
  padding: 0 var(--space-4);
  border: 1px solid transparent;
  border-radius: var(--radius-sm);
  background: var(--color-accent);
  color: #fff;
  font: 500 var(--text-sm) / 1 var(--font-sans);
  white-space: nowrap;
  cursor: pointer;
  transition: background-color var(--dur) var(--ease);
}

.place-order-btn:hover:not(:disabled) {
  background: var(--color-accent-hover);
}

.place-order-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.empty-state {
  padding: var(--space-8);
  text-align: center;
  color: var(--color-text-muted);
  font-size: var(--text-sm);
}

.success-banner {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-4);
  margin-bottom: var(--grid-gap);
  padding: var(--space-3) var(--space-4);
  background: var(--color-success-soft);
  border: 1px solid var(--color-success);
  border-radius: var(--radius-md);
  color: var(--color-success-text);
  font-size: var(--text-sm);
}

.success-banner a {
  color: var(--color-success-text);
  font-weight: 600;
}
</style>
