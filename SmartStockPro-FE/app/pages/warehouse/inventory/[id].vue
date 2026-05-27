<script setup>
import Stockchip from '~/components/stockchip.vue'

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
const page_len = ref(20)
const item_list = ref([])
const transferDialog = ref([])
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
      method: 'GET'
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

const handlePagin = async (new_page) => {
  page.value = new_page
  await fetchItemList()
}

const handleQuerying = async (data) => {
  query.value.query = data.query
  query.value.category_list = data.category_picks
  await fetchItemList()
}

const handleCloseTransfer = async (id) => {
  transferDialog.value[id] = false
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
            <div>
              <v-btn icon="mdi mdi-chevron-left" class="rounded-lg" variant="flat" @click="handlePagin(page - 1)" :disabled="page == 1"></v-btn>
            </div>
            <div class=" flex justify-center text-center items-center">
              <p>{{ page }}</p>
            </div>
            <div>
              <v-btn icon="mdi mdi-chevron-right"class="rounded-lg" variant="flat" @click="handlePagin(page + 1)" :disabled="page == item_list.pagin?.total_pages"></v-btn>
            </div>
          </div>
        </template>

      </v-data-table>
    </div>
  </div>
</template>