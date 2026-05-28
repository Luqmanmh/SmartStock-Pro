<script setup>
import Stockchip from '~/components/stockchip.vue'
import { useAuthStore } from '~/stores/auth';
const useAuth = useAuthStore()
const route = useRoute()

useHead({
  title: 'Manage Warehouse Inventory'
})
definePageMeta({
  middleware: 'authmid',
  role: ['staff', 'manager']
})

const api = useApi()
const isloading = ref(true)
const query = ref({
  query: '',
  category_list: []
})

const page = ref(1)
const page_len = ref(10)
const item_list = ref([])
const transferDialog = ref([])
const single_transfer = ref(false)
const warehouse_list = ref([])


const headerItem = [
  { title: "SKU ID", key: "product.sku", align: "center" },
  { title: "Product Name", key: "product.product_name", align: "center" },
  { title: "Category", key: "product.category_name", align: "center" },
  { title: "Stock", key: "current_stock", align: "center" },
  { title: "Status", key: "status", align: "center", sortable: false },
  { title: "Actions", key: "actions", align: "end", sortable: false },
]

const fetchItemList = async () => {
  let error = false
  try {
    isloading.value = true
    item_list.value = await api('warehouse/itemlist', {
      method: 'GET', query: {
        query: query.value?.query,
        category: query.value?.category_list,
        page_len: page_len.value,
        page: page.value
      }
    })
    transferDialog.value = Object.fromEntries(
      item_list.value?.data?.map(element => [element.id, false])
    )
  } catch (err) {
    console.log('error getting items', err)
    error = true
    reloadNuxtApp()
  } finally {
    if (!error) {
      isloading.value = false

    }
  }


}

const fetchWarehouseList = async () => {
  let error = false
  try {
    isloading.value = true
    warehouse_list.value = await api('warehouse/list', {
      method: 'GET', query: {
        ware_id: useAuth.warehouseid
      }
    })
  } catch (err) {
    console.log('error getting items', err)
    error = true
    reloadNuxtApp()
  } finally {
    if (!error) {
      isloading.value = false
    }
  }
}


const handleQuerying = async (data) => {
  query.value.query = data.query
  query.value.category_list = data.category_picks
  await fetchItemList()
}

const handleCloseTransfer = async (id) => {
  if (id){
    transferDialog.value[id] = false
  }
  single_transfer.value = false
  await fetchItemList()
}

onMounted(async () => {
  await Promise.all([
    fetchItemList(),
    fetchWarehouseList(),
  ])

})

</script>

<template>
  <div class="p-10 flex flex-col gap-8" id="main-container">
    <div v-if="useAuth.role?.toLowerCase() === 'admin'" class="flex gap-2">
      <nuxt-link :to="`/warehouse/inventory/${useAuth.warehouseid}`" class="p-1.5 rounded rounded-2"
        :class="route.path.includes('inventory') ? 'bg-c-tertiary text-white' : 'bg-white hover:border hover:border-c-tertiary hover:text-c-tertiary'">Inventory</nuxt-link>
      <nuxt-link :to="`/warehouse/transfer/${useAuth.warehouseid}`" class="p-1.5 rounded rounded-2"
        :class="route.path.includes('transfer') ? 'bg-c-tertiary text-white' : 'bg-white hover:border hover:border-c-tertiary hover:text-c-tertiary!'">Transfer</nuxt-link>
    </div>
    <div class="flex flex-col md:flex-row justify-between gap-5">
      <div>
        <h1 class="text-3xl font-semibold">Inventory Control</h1>
        <p class=" text-gray-600">Manage stock levels, SKU metadata, and global warehouse distribution.</p>
      </div>
      <div class="flex flex-col md:flex-row gap-4">
        <v-btn variant="outlined" prepend-icon="mdi mdi-cloud-upload-outline" color="tertiary">
          Upload Spreadsheet (Bulk)
        </v-btn>
        <v-btn variant="outlined" prepend-icon="mdi mdi-file-pdf-box" color="secondary">
          Download PDF Summary
        </v-btn>
      </div>
    </div>
    <div>
      <Itemsearch @querys="handleQuerying" />
    </div>
    <div class="flex justify-end gap-4">
      <v-btn variant="outlined" prepend-icon="mdi mdi-swap-horizontal" 
      color="tertiary" @click="single_transfer = !single_transfer">Bulk Add/Remove/Transfer</v-btn>

      <v-dialog v-model="single_transfer">
        <Transferdialogbulk :item_count="item_list.pagin.total_items" :warehouse_list="warehouse_list" @close="handleCloseTransfer(null)" />
      </v-dialog>
    </div>
    <div>
      <v-data-table :headers="headerItem" :items="item_list.data" class="shadow-lg border rounded">
        <template #item.current_stock="{ item }">
          <span :class="item.current_stock <= item.product?.minimum_stock ? 'text-tertiary' : ''">
            {{ item.current_stock.toLocaleString() }} units
          </span>
        </template>
        <template #item.status="{ item }">
          <Stockchip :current="item.current_stock" :minimum="item.product?.minimum_stock" />
        </template>
        <template #item.actions="{ item }">
          <div>
            <v-btn @click="transferDialog[item.id] = !transferDialog[item.id]" icon="" variant="outlined"
              color="secondary" class="rounded-lg" size="small">
              <v-icon size="x-large">mdi mdi-swap-horizontal</v-icon>
            </v-btn>

            <v-dialog v-model="transferDialog[item.id]" width="auto">
              <Transferdialog :item="item" :warehouse_list="warehouse_list" @close="handleCloseTransfer(item.id)" />
            </v-dialog>
          </div>
        </template>
        <template #bottom>
          <div class="border-t flex justify-center gap-5 py-3">
            <v-pagination :length="item_list.pagin?.total_pages" active-color="tertiary" v-model="page"
              :total-visible="5" @update:model-value="fetchItemList()">
            </v-pagination>
          </div>
        </template>

      </v-data-table>
    </div>
  </div>
</template>