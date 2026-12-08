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
  font-size: 0.813rem;
  color: #94a3b8;
  margin-top: 0.25rem;
}

.budget-card {
  padding: 1.5rem;
  margin-bottom: 1.5rem;
}

.budget-readout {
  font-size: 2.5rem;
  font-weight: 700;
  color: #0f172a;
  margin-bottom: 1rem;
}

.budget-slider {
  width: 100%;
  accent-color: #3b82f6;
}

.budget-range {
  display: flex;
  justify-content: space-between;
  font-size: 0.813rem;
  color: #64748b;
  margin-top: 0.25rem;
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.table-header.refreshing {
  opacity: 0.7;
}

.place-order-btn {
  background: #0f172a;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 0.5rem 1.25rem;
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
}

.place-order-btn:hover:not(:disabled) {
  background: #1e293b;
}

.place-order-btn:disabled {
  background: #cbd5e1;
  cursor: not-allowed;
}

.num {
  text-align: right;
}

.empty-state {
  padding: 2rem;
  text-align: center;
  color: #64748b;
  font-size: 0.938rem;
}

.success-banner {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  background: #f0fdf4;
  border: 1px solid #bbf7d0;
  color: #166534;
  padding: 1rem;
  border-radius: 8px;
  margin: 0 0 1.5rem;
  font-size: 0.938rem;
}

.success-banner a {
  color: #166534;
  font-weight: 600;
}
</style>
