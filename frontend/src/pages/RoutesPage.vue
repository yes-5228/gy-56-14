<template>
  <section class="page-stack">
    <div class="filter-panel">
      <div class="filter-group">
        <label class="filter-label">预算区间</label>
        <div class="price-inputs">
          <input
            v-model="minPrice"
            type="number"
            min="0"
            placeholder="最低价格"
          />
          <span class="price-separator">—</span>
          <input
            v-model="maxPrice"
            type="number"
            min="0"
            placeholder="最高价格"
          />
          <span class="price-unit">元</span>
        </div>
      </div>
      <div class="filter-group">
        <label class="filter-label">价格排序</label>
        <select v-model="sortOrder">
          <option value="default">默认排序</option>
          <option value="price_asc">价格从低到高</option>
          <option value="price_desc">价格从高到低</option>
        </select>
      </div>
      <button v-if="hasActiveFilter" class="reset-btn" type="button" @click="resetFilters">
        重置筛选
      </button>
    </div>
    <div class="metrics-row">
      <MetricCard label="线路数量" :value="filteredRoutes.length" hint="覆盖多目的地线路" />
      <MetricCard label="成团中" :value="formingCount" hint="持续收客线路" />
      <MetricCard label="平均预算" :value="averageBudget" hint="按线路预计总价" />
    </div>
    <div v-if="filteredRoutes.length === 0" class="empty-state">
      没有找到符合预算条件的线路
    </div>
    <div v-else class="route-grid">
      <RouteCard v-for="route in filteredRoutes" :key="route.id" :route="route" />
    </div>
  </section>
</template>

<script setup>
import { computed, ref } from "vue";
import MetricCard from "../components/MetricCard.vue";
import RouteCard from "../components/RouteCard.vue";

const props = defineProps({
  routes: { type: Array, required: true },
});

const minPrice = ref("");
const maxPrice = ref("");
const sortOrder = ref("default");

function isValidPrice(value) {
  return value !== "" && !isNaN(Number(value)) && Number(value) >= 0;
}

const hasActiveFilter = computed(() => {
  return isValidPrice(minPrice.value) || isValidPrice(maxPrice.value) || sortOrder.value !== "default";
});

const filteredRoutes = computed(() => {
  let result = [...props.routes];

  if (isValidPrice(minPrice.value)) {
    const min = Number(minPrice.value);
    result = result.filter((route) => Number(route.estimated_cost) >= min);
  }
  if (isValidPrice(maxPrice.value)) {
    const max = Number(maxPrice.value);
    result = result.filter((route) => Number(route.estimated_cost) <= max);
  }

  if (sortOrder.value === "price_asc") {
    result.sort((a, b) => Number(a.estimated_cost) - Number(b.estimated_cost));
  } else if (sortOrder.value === "price_desc") {
    result.sort((a, b) => Number(b.estimated_cost) - Number(a.estimated_cost));
  }

  return result;
});

const formingCount = computed(() => filteredRoutes.value.filter((route) => route.status === "forming").length);
const averageBudget = computed(() => {
  if (!filteredRoutes.value.length) return "¥0";
  const total = filteredRoutes.value.reduce((sum, route) => sum + Number(route.estimated_cost), 0);
  return `¥${Math.round(total / filteredRoutes.value.length)}`;
});

function resetFilters() {
  minPrice.value = "";
  maxPrice.value = "";
  sortOrder.value = "default";
}
</script>
